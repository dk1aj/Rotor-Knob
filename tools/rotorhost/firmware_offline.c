/* SPDX-License-Identifier: Apache-2.0 */
/* Link the real settings and UDP task against deterministic NVS, RTOS and
 * socket responses. No socket or device is opened by this test. */
#include "rotor_settings.h"
#include "rotor_client.h"
#include "rotor.h"
#include "net_prov.h"
#include "nvs.h"
#include "esp_netif.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "lwip/inet.h"
#include "lwip/sockets.h"
#include <assert.h>
#include <setjmp.h>
#include <stdio.h>
#include <string.h>

typedef struct { unsigned char bytes[1024]; size_t size; } slot_t;
static slot_t active, backup, favorites, staged;
static slot_t *destination;
static bool fail_commit;
static bool connected = true;
static net_wifi_t wifi[NET_PROV_WIFIS];
static int wifi_count, lock;
static vfo_cfg_t old_cfg = { .radio_host = "192.0.2.10", .radio_port = 12000 };
static int64_t now = 1000000;
static void (*task_fn)(void *);
static int stage, sockets, closes, sends, moves, fd_open;
static unsigned reconnects;
static uint16_t bound_port, dest_port;
static uint32_t dest_ip;
static char last_packet[80];
static jmp_buf completed;
static void (*observe_link)(bool network, bool controller, bool demo);
static void (*observe_target)(uint16_t target, bool pending);
static bool fail_send;
static int target_step;

esp_err_t nvs_open(const char *ns, int mode, nvs_handle_t *out)
{ assert(!strcmp(ns,"rotorcfg")); if (!active.size && mode == NVS_READONLY) return ESP_ERR_NVS_NOT_FOUND; *out = 1; return ESP_OK; }
esp_err_t nvs_get_blob(nvs_handle_t h, const char *key, void *out, size_t *len)
{ (void)h; slot_t *s = !strcmp(key,"active") ? &active : !strcmp(key,"favorites") ? &favorites : &backup; if (!s->size) return ESP_ERR_NVS_NOT_FOUND; if (*len < s->size) return ESP_ERR_INVALID_SIZE; *len = s->size; memcpy(out,s->bytes,*len); return ESP_OK; }
esp_err_t nvs_set_blob(nvs_handle_t h, const char *key, const void *value, size_t len)
{ (void)h; assert(len <= sizeof staged.bytes); destination = !strcmp(key,"active") ? &active : !strcmp(key,"favorites") ? &favorites : &backup; staged.size = len; memcpy(staged.bytes,value,len); return ESP_OK; }
esp_err_t nvs_commit(nvs_handle_t h)
{ (void)h; if (fail_commit) return ESP_FAIL; *destination = staged; return ESP_OK; }
void nvs_close(nvs_handle_t h) { (void)h; }
SemaphoreHandle_t xSemaphoreCreateMutex(void) { return &lock; }
int xSemaphoreTake(SemaphoreHandle_t m, unsigned ticks) { (void)ticks; assert(!*m); *m=1; return 1; }
int xSemaphoreGive(SemaphoreHandle_t m) { assert(*m); *m=0; return 1; }
const vfo_cfg_t *net_prov_cfg(void) { return &old_cfg; }
uint8_t net_prov_brightness(void) { return 65; }
bool net_prov_turned(void) { return true; }
void net_prov_screen(net_screen_t *out) { *out=(net_screen_t){NET_SAVER_CLOCK,2,0,0}; }
bool net_prov_wifi_get(int i, net_wifi_t *out) { if(i<0||i>=wifi_count)return false; *out=wifi[i];return true; }
esp_err_t net_prov_wifi_add(const char *ssid, const char *pass)
{ if(wifi_count<NET_PROV_WIFIS)++wifi_count; memmove(wifi+1,wifi,(wifi_count-1)*sizeof wifi[0]); snprintf(wifi[0].ssid,sizeof wifi[0].ssid,"%s",ssid); snprintf(wifi[0].pass,sizeof wifi[0].pass,"%s",pass); return ESP_OK; }
esp_err_t net_prov_wifis_save(const net_wifi_t *list,int n) { assert(n>=0&&n<=NET_PROV_WIFIS); wifi_count=n; if(n)memcpy(wifi,list,n*sizeof wifi[0]);return ESP_OK; }
bool net_prov_is_connected(void) { return connected; }
esp_netif_t *esp_netif_get_handle_from_ifkey(const char *key) { static esp_netif_t nic; assert(!strcmp(key,"WIFI_STA_DEF"));return &nic; }
esp_err_t esp_netif_get_ip_info(esp_netif_t *n,esp_netif_ip_info_t *ip) { (void)n;ip->ip.addr=htonl(0xC0000232);return ESP_OK; }
int64_t esp_timer_get_time(void) { return now; }
int xTaskCreate(void (*task)(void *),const char *name,unsigned stack,void *arg,unsigned prio,void *handle)
{ (void)name;(void)stack;(void)arg;(void)prio;(void)handle;task_fn=task;return 1; }

static void validate_storage(void)
{
    assert(rotor_settings_load()==ESP_OK);
    rotor_config_t c; uint32_t gen=rotor_settings_get(&c);
    assert(c.encoder_step==5 && c.brightness==65 && c.rotation==180 && c.saver==1 && c.idle_minutes==2);
    assert(!strcmp(c.host,"192.0.2.10"));
    assert(rotor_config_set(&c,RC_CALLSIGN,"DL1ABC"));
    assert(!strcmp(c.callsign,"DL1ABC"));
    assert(rotor_config_set(&c,RC_LOCATOR,"jo31"));
    assert(!strcmp(c.locator,"JO31"));
    assert(rotor_config_set(&c,RC_LOCATOR,"jo31ab"));
    assert(!strcmp(c.locator,"JO31AB"));
    assert(rotor_config_set(&c,RC_LOCATOR,"jo31ab12"));
    assert(!strcmp(c.locator,"JO31AB12"));
    assert(!rotor_config_set(&c,RC_LOCATOR,"JO31ABC"));
    assert(!rotor_config_set(&c,RC_LOCATOR,"ZZ31AB12"));
    assert(rotor_config_set(&c,RC_SSID,"Simulated WiFi"));
    assert(rotor_config_set(&c,RC_WIFI_PASS,"simulated-password"));
    c.brightness=42;c.ring=0;c.opacity=67;c.saver=2;c.idle_minutes=9;
    c.command_port=13000;c.local_port=13001;c.encoder_step=1;c.long_path=1;c.demo=1;c.haptic=0;
    c.dhcp=0;assert(rotor_config_set(&c,RC_IP,"192.0.2.50"));assert(rotor_config_set(&c,RC_MASK,"255.255.255.0"));
    assert(rotor_config_set(&c,RC_GATEWAY,"192.0.2.1"));assert(rotor_config_set(&c,RC_DNS,"192.0.2.1"));
    assert(rotor_settings_save(&c,gen)==ESP_OK);
    assert(rotor_settings_save(&c,gen)==ESP_ERR_INVALID_STATE);
    assert(rotor_settings_load()==ESP_OK); /* simulated reboot, NVS slots kept */
    rotor_config_t read; gen=rotor_settings_get(&read);
    assert(!memcmp(&c,&read,sizeof c));
    assert(rotor_settings_backup()==ESP_OK);
    read.demo=0;read.brightness=90;
    assert(rotor_settings_save(&read,gen)==ESP_OK);
    gen=rotor_settings_get(NULL);
    assert(rotor_settings_restore(gen)==ESP_OK);
    gen=rotor_settings_get(&read);
    assert(!memcmp(&read,&c,sizeof c));
    assert(!rotor_settings_live_guard(gen)); /* Demo blocks socket access. */
    read.brightness=91; fail_commit=true;
    assert(rotor_settings_save(&read,gen)==ESP_FAIL);
    fail_commit=false;
    assert(rotor_settings_get(&read)==gen && read.brightness==42);
    assert(rotor_settings_load()==ESP_OK);
    gen=rotor_settings_get(&read);
    assert(read.brightness==42 && !strcmp(read.password,"simulated-password"));
    read.mask[0]=0; assert(rotor_settings_save(&read,gen)==ESP_ERR_INVALID_ARG);
    char ip[20];rotor_settings_ip(ip,sizeof ip);assert(!strcmp(ip,"192.0.2.50"));
    rotor_favorites_t f;
    uint32_t rev=rotor_favorites_get(&f);
    assert(rev==1 && !f.slots[0].name[0]);
    assert(rotor_favorite_save(0,"North",0,rev)==ESP_OK);
    assert(rotor_favorite_save(9,"Overlap",450,rev)==ESP_ERR_INVALID_STATE);
    rev=rotor_favorites_get(&f);
    assert(rotor_favorite_save(9,"Overlap",450,rev)==ESP_OK);
    rev=rotor_favorites_get(&f);
    assert(rotor_favorite_save(10,"Invalid",1,rev)==ESP_ERR_INVALID_ARG);
    assert(rotor_favorite_save(1,"Invalid",451,rev)==ESP_ERR_INVALID_ARG);
    assert(rotor_favorite_save(1,"   ",1,rev)==ESP_ERR_INVALID_ARG);
    assert(rotor_favorite_save(1,"\xC0\x80",1,rev)==ESP_ERR_INVALID_ARG);
    assert(rotor_favorite_save(1,"\xED\xA0\x80",1,rev)==ESP_ERR_INVALID_ARG);
    fail_commit=true;
    assert(rotor_favorite_save(1,"Failed",1,rev)==ESP_FAIL);
    fail_commit=false;
    assert(rotor_settings_load()==ESP_OK);
    rev=rotor_favorites_get(&f);
    assert(!strcmp(f.slots[0].name,"North") && f.slots[0].target==0);
    assert(!strcmp(f.slots[9].name,"Overlap") && f.slots[9].target==450 && !f.slots[1].name[0]);
    assert(rotor_favorite_save(0,"",0,rev)==ESP_OK);
    rotor_favorites_get(&f);
    assert(!f.slots[0].name[0]);
    puts("PASS favorites: NVS persistence, slot range, 0/450, conflict, failed commit, delete");
    puts("PASS actual NVS settings module: migration, defaults, all fields, simulated reboot, Wi-Fi backup/restore, invalid input, conflict and commit failure");
}

int fake_socket(int domain,int type,int protocol) { assert(lock && !fd_open && domain==AF_INET && type==SOCK_DGRAM && protocol==IPPROTO_UDP); ++sockets;fd_open=1;return 7; }
int fake_bind(int fd,const struct sockaddr *a,socklen_t len) { (void)len;assert(fd==7&&fd_open);bound_port=((const struct sockaddr_in*)a)->sin_port;return 0; }
int fake_setsockopt(int fd,int level,int name,const void *value,socklen_t len) { (void)fd;(void)level;(void)name;(void)value;(void)len;return 0; }
int fake_close(int fd) { assert(fd==7&&fd_open);fd_open=0;++closes;return 0; }
int fake_sendto(int fd,const void *buf,size_t n,int flags,const struct sockaddr *a,socklen_t len)
{
    (void)flags;(void)len;assert(fd==7&&fd_open&&lock&&n<sizeof last_packet);
    const struct sockaddr_in *d=(const struct sockaddr_in*)a;
    dest_port=d->sin_port;dest_ip=d->sin_addr.s_addr;
    memcpy(last_packet,buf,n);last_packet[n]=0;++sends;
    if(strcmp(last_packet,"<PST>AZ?</PST>"))++moves;
    return fail_send && strcmp(last_packet,"<PST>AZ?</PST>") ? -1 : (int)n;
}
static void live(bool demo,const char *host,uint16_t command_port,uint16_t local_port)
{
    rotor_config_t c;uint32_t gen=rotor_settings_get(&c);
    c.demo=demo; assert(rotor_config_set(&c,RC_HOST,host));c.command_port=command_port;c.local_port=local_port;
    assert(rotor_settings_save(&c,gen)==ESP_OK);
}
void vTaskDelay(unsigned ticks)
{
    now+=(int64_t)ticks*1000;
    rotor_status_t s;rotor_client_status(&s);
    uint32_t gen=rotor_settings_get(NULL);
    if (observe_target) {
        assert(!s.position_valid && !fd_open && closes == 1 && moves == 4);
        connected = true;
        return;
    }
    if(stage==0){assert(s.simulated&&s.position_valid&&sockets==0&&sends==0);uint32_t rev=rotor_client_command_revision();
        if (observe_link) observe_link(true, false, true);
        assert(rotor_client_command_checked(ROTOR_CMD_GO,128,gen,rev)==ESP_OK);
        assert(rotor_client_command_checked(ROTOR_CMD_GO,128,gen,rev)==ESP_ERR_INVALID_STATE);
        rotor_client_test();stage=1;}
    else if(stage==1){assert(s.simulated&&s.geographic_tenths>720&&sends==0);assert(rotor_client_command(ROTOR_CMD_PARK,0,gen)==ESP_OK);live(false,"192.0.2.10",13000,13001);stage=2;}
    else if(stage==8){assert(!s.position_valid&&!s.link_ok&&closes==1&&moves==0);
        if (observe_link) observe_link(false, false, false);
        connected=true;stage=9;}
    else if(stage==13){assert(s.simulated&&s.position_valid&&sockets==3&&closes==3&&moves==1);uint32_t rev=rotor_client_command_revision();
        assert(rotor_client_command(ROTOR_CMD_STOP,0,gen)==ESP_OK);
        assert(rotor_client_command_checked(ROTOR_CMD_PARK,0,gen,rev)==ESP_ERR_INVALID_STATE);
        rotor_client_test();stage=14;}
    else if(stage==14){
        assert(s.simulated&&sockets==3&&moves==1&&s.last_command==ROTOR_CMD_STOP);
        live(false,"192.0.2.11",14000,14001);
        stage=15;
    }
    else if(stage==17){
        assert(!s.position_valid&&!s.link_ok&&!fd_open&&sockets==closes&&moves==1);
        if (++reconnects==100) longjmp(completed,1);
        connected=true;
        stage=15;
    }
    else assert(!"unexpected simulated task delay");
}

static void expect_target(uint16_t target, bool pending, unsigned revision)
{
    const rotor_target_state_t selection = rotor_target_state();
    assert(selection.degrees == target && selection.external_pending == pending && selection.valid == (revision != 0));
    assert(selection.external_revision == revision);
    observe_target(target, pending);
}

static const char *target_receive(struct sockaddr_in *from, rotor_status_t status, uint32_t gen)
{
    const int step = target_step++;
    from->sin_port = htons(ROTOR_EXTERNAL_TARGET_PORT);
    if (step > 0 && step < 16) assert(status.link_ok && status.geographic_tenths == 234);
    if (step < 9) assert(moves == 0);
    switch (step) {
    case 0: from->sin_port = dest_port; return "AZ:23.4\r";
    case 1: expect_target(0, false, 0); return "TARGET:359\r";
    case 2: expect_target(359, true, 1); return "TARGET:359\r";
    case 3: expect_target(359, true, 1); return "TARGET:000\r";
    case 4: expect_target(0, true, 2); return "TARGET:450\r";
    case 5: expect_target(450, true, 3); return "TARGET:451\r";
    case 6: expect_target(450, true, 3); from->sin_addr.s_addr ^= 1u; return "TARGET:333\r";
    case 7: expect_target(450, true, 3); from->sin_port = dest_port; return "TARGET:333\r";
    case 8:
        expect_target(450, true, 3);
        assert(status.invalid_replies == 3 && status.replies == 1);
        assert(status.target_packets == 4 && status.invalid_target_packets == 3);
        assert(rotor_client_command(ROTOR_CMD_GO, 359, gen) == ESP_ERR_INVALID_STATE);
        fail_send = true;
        assert(rotor_client_command(ROTOR_CMD_GO, 450, gen) == ESP_OK);
        break;
    case 9:
        expect_target(450, true, 3);
        assert(moves == 1 && status.last_command == ROTOR_CMD_GO && !status.last_send_ok);
        fail_send = false;
        assert(rotor_client_command(ROTOR_CMD_PARK, 0, gen) == ESP_OK);
        break;
    case 10:
        expect_target(450, true, 3);
        assert(moves == 2 && status.last_command == ROTOR_CMD_PARK && status.last_send_ok);
        assert(rotor_client_command(ROTOR_CMD_GO, 450, gen) == ESP_OK);
        break;
    case 11:
        expect_target(450, false, 3);
        assert(moves == 3 && status.last_command == ROTOR_CMD_GO && status.last_send_ok);
        return "TARGET:450\r";
    case 12:
        expect_target(450, false, 3);
        assert(rotor_target_select(17));
        return "TARGET:450\r";
    case 13: expect_target(17, false, 3); return "TARGET:092\r";
    case 14:
        expect_target(92, true, 4);
        assert(rotor_client_command(ROTOR_CMD_STOP, 92, gen) == ESP_OK);
        /* A new value received after the STOP was queued belongs to the next alert. */
        return "TARGET:093\r";
    case 15:
        expect_target(93, true, 5);
        assert(moves == 4 && status.last_command == ROTOR_CMD_STOP && status.last_send_ok);
        connected = false;
        break;
    case 16:
        assert(!status.link_ok && sockets == 2);
        expect_target(93, true, 5);
        return "TARGET:093\r";
    case 17:
        expect_target(93, true, 5);
        assert(!status.link_ok && moves == 4);
        assert(rotor_client_command(ROTOR_CMD_STOP, 93, gen) == ESP_OK);
        break;
    case 18:
        expect_target(93, false, 5);
        assert(!status.link_ok && moves == 5 && status.last_command == ROTOR_CMD_STOP && status.last_send_ok);
        from->sin_port = dest_port;
        return "AZ:0.0\r";
    case 19:
        assert(status.link_ok && status.geographic_tenths == 0 && moves == 5);
        expect_target(93, false, 5);
        now += 36000000;
        break;
    case 20:
        assert(!status.link_ok && !status.position_valid);
        expect_target(93, false, 5);
        from->sin_port = dest_port;
        return "AZ:bad\r";
    case 21:
        expect_target(93, false, 5);
        return "TARGET:451\r";
    case 22:
        expect_target(93, false, 5);
        return "TARGET:000\r";
    case 23:
        expect_target(0, true, 6);
        live(false, "192.0.2.11", 12000, 12001);
        break;
    case 24:
        assert(!status.link_ok && sockets == 3 && moves == 5);
        expect_target(0, true, 6);
        return "TARGET:000\r";
    case 25:
        expect_target(0, true, 6);
        return "TARGET:172\r";
    case 26:
        expect_target(172, true, 7);
        assert(moves == 5 && !status.link_ok);
        /* Wrong sender cannot prove either link or position. */
        from->sin_port = dest_port;
        from->sin_addr.s_addr ^= 1u;
        return ROTOR_AZ_UNAVAILABLE;
    case 27:
        assert(!status.link_ok && !status.position_valid && status.unavailable_replies == 0);
        from->sin_port = dest_port;
        return ROTOR_AZ_UNAVAILABLE;
    case 28:
        assert(status.link_ok && !status.position_valid && !status.position_stale);
        assert(status.unavailable_replies == 1);
        assert(rotor_client_command(ROTOR_CMD_GO, 172, gen) == ESP_ERR_INVALID_STATE);
        assert(rotor_client_command(ROTOR_CMD_PARK, 0, gen) == ESP_ERR_INVALID_STATE);
        assert(rotor_client_command(ROTOR_CMD_STOP, 0, gen) == ESP_OK);
        break;
    case 29:
        assert(moves == 6 && status.link_ok && !status.position_valid);
        expect_target(172, false, 7);
        from->sin_port = dest_port;
        return "AZ:30.0\r";
    case 30:
        assert(status.position_valid && status.link_ok && status.geographic_tenths == 300);
        from->sin_port = dest_port;
        return ROTOR_AZ_UNAVAILABLE;
    case 31:
        assert(status.link_ok && !status.position_valid && status.position_stale);
        assert(status.unavailable_replies == 2 && status.geographic_tenths == 300);
        now += 3000000;
        return "TARGET:173\r";
    case 32:
        assert(!status.link_ok && !status.position_valid && status.position_stale);
        expect_target(173, true, 8);
        from->sin_port = dest_port;
        return ROTOR_AZ_UNAVAILABLE;
    case 33:
        assert(status.link_ok && !status.position_valid && status.position_stale && moves == 6);
        expect_target(173, true, 8);
        from->sin_port = dest_port;
        return "AZ:45.0\r";
    case 34:
        assert(status.position_valid && status.link_ok && !status.position_stale && status.geographic_tenths == 450);
        expect_target(173, true, 8);
        longjmp(completed, 1);
    default: assert(!"unexpected external target step");
    }
    return NULL;
}
int fake_recvfrom(int fd,void *buf,size_t n,int flags,struct sockaddr *a,socklen_t *len)
{
    (void)flags;(void)len;assert(fd==7&&fd_open&&n>=8);now+=100000;
    rotor_status_t s;rotor_client_status(&s);
    uint32_t gen=rotor_settings_get(NULL);
    struct sockaddr_in *from=(struct sockaddr_in *)a;from->sin_family=AF_INET;from->sin_port=dest_port;from->sin_addr.s_addr=dest_ip;
    const char *reply="AZ:72.0\r";
    if (observe_target) {
        reply = target_receive(from, s, gen);
        if (!reply) return -1;
    }
    else if(stage==2){assert(sockets==1&&bound_port==htons(13001)&&dest_port==htons(13000)&&!strcmp(last_packet,"<PST>AZ?</PST>")&&moves==0);stage=3;}
    else if(stage==3){assert(s.position_valid&&s.link_ok&&!s.simulated&&s.geographic_tenths==720&&moves==0);
        if (observe_link) observe_link(true, true, false);
        reply="AZ:invalid\r";stage=4;}
    else if(stage==4){assert(!s.position_valid&&s.link_ok&&s.position_stale&&s.invalid_replies==1);
        if (observe_link) observe_link(true, true, false);
        from->sin_port=htons(12099);stage=5;}
    else if(stage==5){assert(!s.position_valid&&s.invalid_replies==2);reply="AZ:359.9\r";stage=6;}
    else if(stage==6){assert(s.position_valid&&s.geographic_tenths==3599);now+=3000000;stage=7;return -1;}
    else if(stage==7){assert(!s.position_valid&&!s.link_ok&&moves==0&&!strcmp(last_packet,"<PST>AZ?</PST>"));connected=false;stage=8;return -1;}
    else if(stage==9){assert(!s.position_valid&&sockets==2&&moves==0&&!strcmp(last_packet,"<PST>AZ?</PST>"));reply="AZ:0.0\r";stage=10;}
    else if(stage==10){assert(s.position_valid&&s.link_ok&&s.geographic_tenths==0&&moves==0);assert(rotor_client_command(ROTOR_CMD_GO,128,gen)==ESP_OK);stage=11;}
    else if(stage==11){assert(moves==1&&!strcmp(last_packet,"<PST><AZIMUTH>128</AZIMUTH></PST>"));assert(rotor_client_command(ROTOR_CMD_PARK,0,gen)==ESP_OK);live(false,"192.0.2.11",14000,14001);stage=12;}
    else if(stage==12){assert(sockets==3&&closes==2&&bound_port==htons(14001)&&dest_port==htons(14000)&&dest_ip==htonl(0xC000020B)&&moves==1&&!strcmp(last_packet,"<PST>AZ?</PST>"));live(true,"192.0.2.11",14000,14001);stage=13;}
    else if(stage==15){
        assert(!s.position_valid&&sockets==4+(int)reconnects&&closes==3+(int)reconnects&&moves==1);
        assert(!strcmp(last_packet,"<PST>AZ?</PST>"));
        stage=16;
    }
    else if(stage==16){
        assert(s.position_valid&&s.link_ok&&s.geographic_tenths==720&&moves==1);
        connected=false;
        stage=17;
        return -1;
    }
    else assert(!"unexpected recv stage");
    memcpy(buf,reply,strlen(reply));return (int)strlen(reply);
}

int main(void)
{
    validate_storage();
    /* Migration used the old setting; the running rotor has its own endpoint. */
    old_cfg.radio_host[0] = '\0';
    assert(rotor_client_start()==ESP_OK&&task_fn);
    if(!setjmp(completed))task_fn(NULL);
    puts("PASS actual UDP task: Demo isolation, exact query framing, invalid/source/stale rejection, wrap, query-only reconnect, explicit GO, discarded queued PARK, local Demo STOP");
    printf("PASS UDP stability: %u loss/recovery cycles, %d socket opens and %d closes, no extra rotor commands\n",
           reconnects,sockets,closes);
    return 0;
}
