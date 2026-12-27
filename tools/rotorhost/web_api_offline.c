/* SPDX-License-Identifier: Apache-2.0
 * Host exercise of the verbatim auth and Rotor HTTP handlers. The existing
 * deterministic NVS/UDP host substitutes are shared with firmware_offline.c.
 * No firmware, hardware or network connection is used by this executable. */
#define main firmware_offline_main
#include "firmware_offline.c"
#undef main
#include "rotor.h"
#include "cJSON.h"
#include "audio_out.h"
#include "kvstore.h"
#include "ptt_fsm.h"
#include "radio.h"
#include <stdlib.h>
#include <strings.h>

enum { HTTP_GET, HTTP_POST };
enum { HTTPD_400_BAD_REQUEST=400, HTTPD_500_INTERNAL_SERVER_ERROR=500 };
typedef struct {
    int method, status;
    const char *uri, *auth, *csrf, *body, *host;
    size_t content_len, consumed;
    char response[8192];
    const char *sent;
    size_t sent_len;
    char content_type[64], encoding[16], cache[32], frame[32], csp[256];
    char auth_challenge[64], nosniff[32], location[96];
    void *user_ctx;
} httpd_req_t;
typedef esp_err_t (*httpd_handler_t)(httpd_req_t *);
typedef struct { const char *uri; int method; httpd_handler_t handler; void *user_ctx; } httpd_uri_t;
typedef int httpd_err_code_t;
typedef esp_err_t (*httpd_err_handler_t)(httpd_req_t *, httpd_err_code_t);
typedef struct {
    unsigned server_port, max_uri_handlers, stack_size, task_priority, recv_wait_timeout, send_wait_timeout, core_id;
    bool lru_purge_enable;
} httpd_config_t;
typedef struct {
    httpd_uri_t routes[40];
    size_t count, max;
    httpd_err_handler_t on404;
} test_httpd_t;
typedef test_httpd_t *httpd_handle_t;
static test_httpd_t server;
static httpd_handle_t s_srv;
#define HTTPD_DEFAULT_CONFIG() ((httpd_config_t){0})
#define HTTPD_404_NOT_FOUND 404
#define KV_TEST_URIS 0
#define PORTAL_URIS 3
#define WIFI_URIS 2
#define SDR_URIS 0
#define RADIOS_URIS 3
#define BT_URIS 0
#define BT_DIAG_JSON_SIZE 448
static int bt_diag_json(char *buffer, size_t capacity)
{ return snprintf(buffer, capacity, "{\"uart_running\":true,\"present\":false}"); }
static bool default_login;
static bool hotspot;
static const char *request_host = "192.0.2.50";
static unsigned noted;
static uint32_t rotor_web_session=12345678;
#include "web_resources.inc"
#define MALLOC_CAP_INTERNAL 1
#define MALLOC_CAP_SPIRAM 2
#define EXT_RAM_BSS_ATTR
static size_t heap_caps_get_free_size(int caps) { (void)caps; return 1000; }
static size_t heap_caps_get_total_size(int caps) { (void)caps; return 2000; }
static size_t heap_caps_get_minimum_free_size(int caps) { (void)caps; return 900; }
typedef struct { char version[32]; } esp_app_desc_t;
static const esp_app_desc_t fixture_app={ROTOR_TEST_VERSION};
#define esp_app_get_description() (&fixture_app)
void audio_out_stats(audio_stats_t *out) { *out=(audio_stats_t){0}; }
uint8_t net_prov_boot_count(void) { return 0; }
uint8_t net_prov_volume(void) { return 0; }
static bool storage_ready = true;
bool kv_storage_ready(void) { return storage_ready; }
void kv_status(kv_status_t *out) { *out=(kv_status_t){ .where=storage_ready ? KV_IN_NVS : KV_STORAGE_ERROR }; }
const char *kv_where_word(kv_where_t where) { return where==KV_STORAGE_ERROR ? "storage fault" : "memory"; }
const char *ptt_state_name(ptt_state_t state) { assert(state==PTT_IDLE); return "IDLE"; }
enum { KNOB_PWR_USB=1, KNOB_PWR_BATTERY };
typedef struct { int src, mv, pct; } board_power_t;
static void board_power_get(board_power_t *out) { *out=(board_power_t){.mv=-1,.pct=-1}; }
static void netif_addr(const char *key,char *out,size_t cap)
{
    assert(!strcmp(key,"ETH_DEF") || !strcmp(key,"WIFI_STA_DEF"));
    snprintf(out,cap,"%s",connected && !strcmp(key,"WIFI_STA_DEF") ? "192.0.2.50" : "");
}
typedef enum { UI_ROTOR_NONE, UI_ROTOR_GO, UI_ROTOR_STOP, UI_ROTOR_PARK, UI_ROTOR_CONFIG } ui_rotor_action_t;
static uint16_t ui_rotor_target(void) { return rotor_target_state().degrees; }
static bool ui_rotor_select_target(uint16_t target)
{ return rotor_target_select(target); }
static void ui_rotor_note_command(ui_rotor_action_t action) { noted=action; }

const char *net_prov_web_user(void) { return "operator"; }
const char *net_prov_web_pass(void) { return "fixture-pass"; }
bool net_prov_web_is_default(void) { return default_login; }
static void client_addr(httpd_req_t *r,char *a,size_t len,bool *usb)
{ (void)r; if(len)a[0]=0; *usb=false; }
/* The HTTP server's local endpoint, substituted without opening a socket. */
#define AF_INET6 10
#define INET6_ADDRSTRLEN 46
struct in6_addr { unsigned char s6_addr[16]; };
struct sockaddr_in6 { unsigned short sin6_family, sin6_port; unsigned flow; struct in6_addr sin6_addr; };
struct sockaddr_storage { unsigned short ss_family; unsigned char data[126]; };
#define IN6_IS_ADDR_V4MAPPED(addr) (!memcmp((addr)->s6_addr,"\0\0\0\0\0\0\0\0\0\0\xff\xff",12))
static int httpd_req_to_sockfd(httpd_req_t *r) { (void)r; return 7; }
static int getsockname(int fd, struct sockaddr *addr, socklen_t *len)
{
    assert(fd==7 && *len>=sizeof(struct sockaddr_in));
    struct sockaddr_in local={.sin_family=AF_INET,.sin_addr={htonl(0xc0000232)}};
    memcpy(addr,&local,sizeof local);*len=sizeof local;return 0;
}
static const char *inet_ntop(int af, const void *raw, char *out, socklen_t len)
{
    const unsigned char *a=raw;
    assert(af==AF_INET);
    snprintf(out,len,"%u.%u.%u.%u",a[0],a[1],a[2],a[3]);return out;
}
static int inet_pton(int af, const char *ip, void *raw)
{ (void)af;(void)ip;(void)raw;assert(!"unexpected IPv6 fixture");return 0; }
/* Decoder substitute: check known encoded fixture credentials and rejected
 * credentials. The firmware continues to use mbedtls_base64_decode. */
static int mbedtls_base64_decode(unsigned char *out,size_t cap,size_t *n,
                                 const unsigned char *in,size_t len)
{
    const char *value=NULL;
    if(len==28&&!memcmp(in,"b3BlcmF0b3I6Zml4dHVyZS1wYXNz",len))value="operator:fixture-pass";
    if(len==8&&!memcmp(in,"YmFkOmJh",len))value="bad:ba";
    if(!value||strlen(value)>cap)return -1;
    *n=strlen(value);memcpy(out,value,*n);return 0;
}
static esp_err_t httpd_req_get_hdr_value_str(httpd_req_t *r,const char *name,char *out,size_t cap)
{
    const char *value=!strcmp(name,"Authorization")?r->auth:!strcmp(name,"X-Rotor-Request")?r->csrf:
                      !strcmp(name,"Host")?r->host:NULL;
    if(!value||strlen(value)>=cap)return ESP_FAIL;
    strcpy(out,value);return ESP_OK;
}
static esp_err_t httpd_resp_set_status(httpd_req_t *r,const char *status)
{ r->status=atoi(status); return ESP_OK; }
static esp_err_t httpd_resp_set_hdr(httpd_req_t *r,const char *key,const char *value)
{
    if (!strcmp(key,"Content-Encoding")) snprintf(r->encoding,sizeof r->encoding,"%s",value);
    else if (!strcmp(key,"Cache-Control")) snprintf(r->cache,sizeof r->cache,"%s",value);
    else if (!strcmp(key,"X-Frame-Options")) snprintf(r->frame,sizeof r->frame,"%s",value);
    else if (!strcmp(key,"Content-Security-Policy")) snprintf(r->csp,sizeof r->csp,"%s",value);
    else if (!strcmp(key,"WWW-Authenticate")) snprintf(r->auth_challenge,sizeof r->auth_challenge,"%s",value);
    else if (!strcmp(key,"X-Content-Type-Options")) snprintf(r->nosniff,sizeof r->nosniff,"%s",value);
    else if (!strcmp(key,"Location")) snprintf(r->location,sizeof r->location,"%s",value);
    return ESP_OK;
}
static esp_err_t httpd_resp_set_type(httpd_req_t *r,const char *type)
{ snprintf(r->content_type,sizeof r->content_type,"%s",type);return ESP_OK; }
static esp_err_t httpd_resp_sendstr(httpd_req_t *r,const char *body)
{ assert(strlen(body)<sizeof r->response);strcpy(r->response,body);return ESP_OK; }
static esp_err_t httpd_resp_send(httpd_req_t *r,const char *body,int n)
{ assert(n>=0);r->sent=body;r->sent_len=(size_t)n;return ESP_OK; }
static esp_err_t httpd_resp_send_err(httpd_req_t *r,int status,const char *body)
{ r->status=status;return httpd_resp_sendstr(r,body); }
static esp_err_t httpd_resp_send_500(httpd_req_t *r)
{ return httpd_resp_send_err(r,500,"allocation"); }
static esp_err_t httpd_resp_send_404(httpd_req_t *r)
{ return httpd_resp_send_err(r,404,"not found"); }
static int httpd_req_recv(httpd_req_t *r,char *buf,size_t n)
{
    /* Partial receives exercise the handler's read loop. */
    if(n>17)n=17;
    if(n>r->content_len-r->consumed)n=r->content_len-r->consumed;
    memcpy(buf,r->body+r->consumed,n);r->consumed+=n;return (int)n;
}
static size_t web_allocations, web_peak;
static void *web_malloc(size_t size)
{
    void *result=malloc(size);
    if(result && ++web_allocations>web_peak) web_peak=web_allocations;
    return result;
}
static void web_free(void *ptr)
{
    if(ptr) { assert(web_allocations); --web_allocations; }
    free(ptr);
}
#define malloc web_malloc
#define free web_free
#include "web_handlers.inc"
#undef free
#undef malloc

/* Other endpoints are registered by the real webcfg_start. Exercise their
 * verified production entry guards without running administrative operations. */
#include "web_guard_routes.inc"
#define UNUSED_ROUTE(name) static esp_err_t name(httpd_req_t *r) { (void)r; return ESP_OK; }
UNUSED_ROUTE(radio_get)
UNUSED_ROUTE(radio_set)
UNUSED_ROUTE(radio_endpoint)
UNUSED_ROUTE(scan_get)
UNUSED_ROUTE(join_post)
UNUSED_ROUTE(join_get)
#undef UNUSED_ROUTE
bool net_prov_ap_active(void) { return hotspot; }
/* CMake selects clock_client for rotorknob. It is always ready and supplies
 * no additional web routes when ROTOR_KNOB_NO_CLOCK_WEB is defined. */
bool radio_is_ready(void) { return true; }
static size_t radio_web_endpoints(const httpd_uri_t **out) { *out=NULL;return 0; }
static uint32_t esp_random(void) { return 12345678; }
static esp_err_t httpd_start(httpd_handle_t *handle,const httpd_config_t *config)
{
    assert(config->server_port==80 && config->max_uri_handlers<=40);
    server=(test_httpd_t){.max=config->max_uri_handlers};*handle=&server;return ESP_OK;
}
static esp_err_t httpd_register_uri_handler(httpd_handle_t h,const httpd_uri_t *uri)
{
    assert(h && h->count<h->max);
    for(size_t i=0;i<h->count;++i)
        assert(h->routes[i].method!=uri->method || strcmp(h->routes[i].uri,uri->uri));
    h->routes[h->count++]=*uri;return ESP_OK;
}
static esp_err_t httpd_register_err_handler(httpd_handle_t h,httpd_err_code_t code,httpd_err_handler_t handler)
{ assert(code==404);h->on404=handler;return ESP_OK; }
#ifndef ESP_LOGI
#define ESP_LOGI(...) ((void)0)
#endif
#include "web_routes.inc"

static const char *auth="Basic b3BlcmF0b3I6Zml4dHVyZS1wYXNz";
static httpd_req_t route_request(const char *uri,int method,const char *authorization,int expected)
{
    httpd_req_t r={.method=method,.status=200,.uri=uri,.auth=authorization};
    const size_t path_len=strcspn(uri,"?");
    const httpd_uri_t *route=NULL;
    for(size_t i=0;i<server.count;++i)
        if(server.routes[i].method==method && strlen(server.routes[i].uri)==path_len &&
           !strncmp(server.routes[i].uri,uri,path_len)) { route=&server.routes[i];break; }
    esp_err_t err;
    if(route){r.user_ctx=route->user_ctx;err=route->handler(&r);}
    else err=server.on404(&r,HTTPD_404_NOT_FOUND);
    if(err!=ESP_OK||r.status!=expected)fprintf(stderr,"%s: expected %d, got %d\n",uri,expected,r.status);
    assert(err==ESP_OK&&r.status==expected&&!r.auth_challenge[0]);return r;
}
static void check_routes(void)
{
    assert(webcfg_start()==ESP_OK && server.count==server.max);
    httpd_req_t diag=route_request("/api/companion",HTTP_GET,NULL,200);
    assert(!diag.auth_challenge[0] && strstr(diag.response,"\"present\":false"));
    route_request("/api/companion",HTTP_POST,NULL,404);
    route_request("/api/bt",HTTP_GET,NULL,404);
    route_request("/api/bt",HTTP_POST,NULL,404);
    route_request("/api/bt/update",HTTP_POST,NULL,404);
    hotspot=true;
    route_request("/api/companion",HTTP_GET,NULL,404);
    hotspot=false;
    httpd_req_t r=route_request("/config",HTTP_GET,NULL,200);
    assert(!r.auth_challenge[0] && r.sent==rotor_html_start);
    r=route_request("/config?login=1",HTTP_GET,NULL,200);
    assert(r.sent==rotor_html_start);
    route_request("/config?login=1",HTTP_GET,"Basic YmFkOmJh",200);
    route_request("/config?login=1",HTTP_GET,auth,200);
    r=route_request("/",HTTP_GET,NULL,200);
    assert(!r.auth_challenge[0]);
    if(r.sent==radio_html_start)fprintf(stderr,"ROUTING REGRESSION: authenticated root returned legacy radio.html (%zu bytes) while clock_client is ready\n",r.sent_len);
    assert(r.sent==dashboard_html_gz_start && r.sent_len==sizeof asset_dashboard_html_gz);
    assert(!strcmp(r.content_type,"text/html; charset=utf-8") && !strcmp(r.encoding,"gzip"));
    assert(!strcmp(r.cache,"no-store") && !strcmp(r.nosniff,"nosniff") && strstr(r.csp,"frame-ancestors 'none'"));
    assert(strstr(r.csp,"img-src 'self' blob:"));
    assert((unsigned char)r.sent[0]==0x1f && (unsigned char)r.sent[1]==0x8b);
#ifdef ROTOR_BEAM_MAP_AVAILABLE
    r=route_request("/beam-map.svg",HTTP_GET,NULL,200);
    assert(r.sent==beam_map_svg_gz_start && r.sent_len==sizeof asset_beam_map_svg_gz);
    assert(!strcmp(r.content_type,"image/svg+xml") && !strcmp(r.nosniff,"nosniff") && !strcmp(r.encoding,"gzip"));
    assert(!strcmp(r.cache,"no-store"));
    assert(!strcmp(r.csp,"default-src 'none'; sandbox"));
    assert((unsigned char)r.sent[0]==0x1f && (unsigned char)r.sent[1]==0x8b);
#else
    route_request("/beam-map.svg",HTTP_GET,NULL,404);
#endif
    route_request("/beam-map.svg",HTTP_POST,NULL,404);
    route_request("/beam-map.png",HTTP_GET,NULL,404);
    r=route_request("/?refresh=1",HTTP_GET,auth,200);
    assert(r.sent==dashboard_html_gz_start);
    r=route_request("/config",HTTP_GET,auth,200);
    assert(r.sent==rotor_html_start && r.sent_len==sizeof asset_rotor_html-1);
    assert(!strcmp(r.content_type,"text/html") && !r.encoding[0] && !strcmp(r.cache,"no-store") && !strcmp(r.frame,"DENY"));
    route_request("/radio",HTTP_GET,auth,404);
    route_request("/api/radio",HTTP_GET,auth,404);
    route_request("/api/radio/set",HTTP_GET,auth,404);
    route_request("/api/radio/set",HTTP_POST,auth,404);
    route_request("/api/card",HTTP_POST,auth,404);
    route_request("/api/status",HTTP_GET,NULL,200);
    route_request("/tz.txt",HTTP_GET,NULL,200);
    const char *protected_gets[]={"/api/config","/api/ota","/api/coredump","/api/report","/api/screenshot","/api/wifi","/api/radios"};
    const char *protected_posts[]={"/api/config","/api/ota","/api/ota/upload","/api/reboot","/api/wifi","/api/radios","/api/radios/switch"};
    for(size_t i=0;i<sizeof protected_gets/sizeof *protected_gets;++i)
        route_request(protected_gets[i],HTTP_GET,NULL,403);
    for(size_t i=0;i<sizeof protected_posts/sizeof *protected_posts;++i){
        route_request(protected_posts[i],HTTP_POST,NULL,403);
        route_request(protected_posts[i],HTTP_POST,auth,403); /* missing CSRF header */
    }
    storage_ready=false;
    r=route_request("/api/status",HTTP_GET,NULL,200);
    assert(strstr(r.response,"\"settings\":\"storage fault\"") && !strstr(r.response,"card_prepare"));
    route_request("/api/config",HTTP_GET,auth,403);
    route_request("/api/rotor",HTTP_GET,NULL,200);
    storage_ready=true;
    default_login=true;
    r=route_request("/",HTTP_GET,NULL,200);
    assert(r.sent==dashboard_html_gz_start && !r.auth_challenge[0]);
    r=route_request("/config",HTTP_GET,NULL,200);
    assert(r.sent==rotor_html_start);
    route_request("/config?login=1",HTTP_GET,auth,200);
    route_request("/api/rotor",HTTP_GET,NULL,200);
    route_request("/api/config",HTTP_GET,auth,200);
    route_request("/api/ota",HTTP_GET,auth,403);
    default_login=false;
    hotspot=true;
#ifdef ROTOR_BEAM_MAP_AVAILABLE
    route_request("/beam-map.svg",HTTP_GET,NULL,404);
#else
    r=route_request("/beam-map.svg",HTTP_GET,NULL,302);
    assert(!strcmp(r.location,"http://192.168.4.1/"));
#endif
    r=route_request("/",HTTP_GET,NULL,200);
    assert(r.sent==portal_html_start && !strcmp(r.cache,"no-store"));
    r=route_request("/radio",HTTP_GET,auth,302);
    assert(!strcmp(r.location,"http://192.168.4.1/"));
    route_request("/api/config",HTTP_GET,auth,403);
    hotspot=false;
    puts("PASS production routes: public dashboard/settings/status, administrative guards, card route removed, storage-fault auth blocked, companion diagnostics and captive portal");
#ifdef ROTOR_BEAM_MAP_AVAILABLE
    puts("PASS local gzipped SVG route, MIME, caching, CSP, provisioning and POST rejection");
#else
    puts("PASS no-map firmware routes and compass dashboard");
#endif
}
static httpd_req_t request(const char *authorization,const char *csrf,const char *body,int expected)
{
    httpd_req_t r={.method=body?HTTP_POST:HTTP_GET,.status=200,.uri="/api/rotor",
                   .auth=authorization,.csrf=csrf,.host=request_host,.body=body,.content_len=body?strlen(body):0};
    esp_err_t err=body?rotor_post(&r):rotor_get(&r);
    if(err!=ESP_OK||r.status!=expected)fprintf(stderr,"HTTP expected %d got %d: %s\n",expected,r.status,r.response);
    assert(err==ESP_OK&&r.status==expected&&!r.auth_challenge[0]&&web_allocations==0);
    return r;
}
static cJSON *read_state(void)
{
    httpd_req_t r=request(NULL,NULL,NULL,200);
    cJSON *json=cJSON_Parse(r.response);assert(json);
    return json;
}
static unsigned number(const cJSON *obj,const char *key)
{ const cJSON *v=cJSON_GetObjectItemCaseSensitive(obj,key);assert(cJSON_IsNumber(v));return (unsigned)v->valuedouble; }

static void check_connectivity(bool network, bool controller, bool demo)
{
    httpd_req_t r=route_request("/api/status",HTTP_GET,NULL,200);
    cJSON *status=cJSON_Parse(r.response);
    assert(status);
    assert(!strcmp(cJSON_GetObjectItem(status,"transport")->valuestring,network ? "WiFi" : "offline"));
    assert(!strcmp(cJSON_GetObjectItem(status,"link")->valuestring,controller ? "READY" : "DOWN"));
    cJSON_Delete(status);

    status=read_state();
    assert(cJSON_IsTrue(cJSON_GetObjectItem(status,"wifi_connected"))==network);
    assert(cJSON_IsTrue(cJSON_GetObjectItem(status,"link_ok"))==(controller || demo));
    assert(cJSON_IsTrue(cJSON_GetObjectItem(status,"simulated"))==demo);
    cJSON_Delete(status);
    puts("PASS HTTP status distinguishes WLAN, live rotor feedback and DEMO");
}

static void check_external_target(uint16_t target, bool pending)
{
    httpd_req_t r = request(NULL, NULL, NULL, 200);
    cJSON *body = cJSON_Parse(r.response);
    assert(body);
    assert(cJSON_GetObjectItemCaseSensitive(body, "target")->valueint == target);
    assert(cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(body, "target_valid")) == rotor_target_state().valid);
    assert(cJSON_GetObjectItemCaseSensitive(body, "external_target_revision")->valueint ==
           (int)rotor_target_state().external_revision);
    rotor_status_t status;
    rotor_client_status(&status);
    assert(cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(body, "link_ok")) == status.link_ok);
    assert(cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(body, "position_stale")) == status.position_stale);
    assert(cJSON_GetObjectItemCaseSensitive(body, "unavailable_replies")->valueint ==
           (int)status.unavailable_replies);
    const cJSON *flag = cJSON_GetObjectItemCaseSensitive(body, "external_target_pending");
    assert(cJSON_IsBool(flag) && cJSON_IsTrue(flag) == pending);
    cJSON_Delete(body);
}

int main(int argc,char **argv)
{
    cJSON_Hooks hooks={web_malloc,web_free};
    cJSON_InitHooks(&hooks);
    check_routes();
    if(argc==2 && !strcmp(argv[1],"connectivity")) {
        observe_link=check_connectivity;
        return firmware_offline_main();
    }
    assert(rotor_settings_load()==ESP_OK);
    if (argc == 2 && !strcmp(argv[1], "external-target")) {
        observe_target = check_external_target;
        live(false, "192.0.2.10", 12000, 12001);
        assert(rotor_client_start() == ESP_OK && task_fn);
        if (!setjmp(completed)) task_fn(NULL);
        puts("PASS external target UDP and HTTP: isolation, range, deduplication, GO/STOP/PARK, send failure and reconnect");
        return 0;
    }
    rotor_config_t config;uint32_t gen=rotor_settings_get(&config);
    config.demo=1;
    strcpy(config.ssid,"Fixture WiFi");strcpy(config.password,"wifi-fixture-secret");
    assert(rotor_settings_save(&config,gen)==ESP_OK);
    assert(rotor_client_start()==ESP_OK);
    if(argc==2 && !strcmp(argv[1],"park")){
        char park[128];
        snprintf(park,sizeof park,"{\"action\":\"park\",\"generation\":%lu,\"web_session\":12345678,\"command_revision\":0}",
                 (unsigned long)rotor_settings_get(NULL));
        request(NULL,"1",park,200);
        assert(noted==UI_ROTOR_PARK&&rotor_client_command_revision()==1);
        request(NULL,"1",park,409);
        request(NULL,"1","{\"action\":\"stop\"}",200);
        assert(noted==UI_ROTOR_STOP&&rotor_client_command_revision()==2);
        puts("PASS anonymous PARK, duplicate rejection and priority STOP");
        return 0;
    }
    httpd_req_t response=request(NULL,NULL,NULL,200);
    assert(!response.auth_challenge[0]&&!strstr(response.response,"wifi-fixture-secret")&&!strstr(response.response,"fixture-pass"));
    assert(strstr(response.response,"\"target_valid\":false"));
    char missing_target[144];
    snprintf(missing_target,sizeof missing_target,
             "{\"action\":\"go\",\"target\":0,\"generation\":%lu,\"web_session\":12345678,\"command_revision\":0}",
             (unsigned long)rotor_settings_get(NULL));
    request(NULL,"1",missing_target,409);
    assert(rotor_client_command_revision()==0);
    request("Basic YmFkOmJh",NULL,NULL,200);
    request(NULL,NULL,"{\"action\":\"test\"}",403);
    request(NULL,"1","{\"action\":\"test\"}",200);
    response=request(NULL,"1","{\"action\":\"export\",\"confirm\":true}",200);
    assert(!strstr(response.response,"wifi-fixture-secret")&&!strstr(response.response,"\"password\"")&&!strstr(response.response,"fixture-pass"));
    uint32_t public_gen=rotor_settings_get(NULL);
    char save_body[512];
    snprintf(save_body,sizeof save_body,"{\"action\":\"save\",\"generation\":%lu,\"fields\":{\"brightness\":\"76\",\"encoder_step\":\"1\",\"rotation\":\"0\",\"saver\":\"2\",\"idle_minutes\":\"3\",\"ring\":\"0\",\"opacity\":\"75\",\"callsign\":\"DL1ABC\",\"locator\":\"jo42\",\"long_path\":\"1\",\"haptic\":\"0\"}}",(unsigned long)public_gen);
    request(NULL,NULL,save_body,403);
    default_login=true;
    request(NULL,"1",save_body,200);
    request(auth,"1",save_body,409);
    default_login=false;
    rotor_config_t saved;
    public_gen=rotor_settings_get(&saved);
    assert(saved.brightness==76&&saved.encoder_step==1&&saved.demo==1&&!strcmp(saved.password,"wifi-fixture-secret"));
    assert(!strcmp(saved.locator,"JO42"));
    snprintf(save_body,sizeof save_body,"{\"action\":\"save\",\"generation\":%lu,\"fields\":{\"brightness\":\"76\"}}",(unsigned long)public_gen);
    request(NULL,"1",save_body,200);
    assert(rotor_settings_get(NULL)==public_gen);
    const char *protected_fields[]={"host","command_port","local_port","ssid","password","dhcp","ip","mask","gateway","dns","demo"};
    for(size_t i=0;i<sizeof protected_fields/sizeof *protected_fields;++i){
        snprintf(save_body,sizeof save_body,"{\"action\":\"save\",\"generation\":%lu,\"fields\":{\"brightness\":\"90\",\"%s\":\"1\"}}",(unsigned long)public_gen,protected_fields[i]);
        request(NULL,"1",save_body,403);
        request("Basic YmFkOmJh","1",save_body,403);
        default_login=true;request(auth,"1",save_body,403);default_login=false;
    }
    assert(rotor_settings_get(&saved)==public_gen&&saved.brightness==76&&!strcmp(saved.password,"wifi-fixture-secret"));
    snprintf(save_body,sizeof save_body,"{\"action\":\"save\",\"generation\":%lu,\"fields\":{\"brightness\":\"91\",\"brightness\":\"92\"}}",(unsigned long)public_gen);
    request(NULL,"1",save_body,400);
    snprintf(save_body,sizeof save_body,"{\"action\":\"save\",\"generation\":%lu,\"fields\":{\"brightness\":\"101\"}}",(unsigned long)public_gen);
    request(NULL,"1",save_body,400);
    /* A stale Wi-Fi snapshot must never overwrite a newly preferred profile. */
    assert(net_prov_wifi_add("New fixture WiFi","new-fixture-secret")==ESP_OK);
    saved.brightness=77;
    assert(rotor_settings_save_preserving_wifi(&saved,public_gen)==ESP_OK);
    public_gen=rotor_settings_get(&saved);
    assert(!strcmp(saved.ssid,"New fixture WiFi")&&!strcmp(saved.password,"new-fixture-secret")&&wifi_count==2);
    response=request(NULL,NULL,NULL,200);
    assert(!strstr(response.response,"new-fixture-secret")&&!strstr(response.response,"wifi-fixture-secret"));
    response=request(NULL,"1","{\"action\":\"export\",\"confirm\":true}",200);
    assert(!strstr(response.response,"new-fixture-secret")&&!strstr(response.response,"wifi-fixture-secret"));
    request(NULL,"1","{\"action\":\"backup\",\"confirm\":true}",403);
    assert(backup.size==0);
    request(auth,"1","{\"action\":\"backup\",\"confirm\":true}",200);
    snprintf(save_body,sizeof save_body,"{\"action\":\"restore\",\"confirm\":true,\"generation\":%lu}",(unsigned long)public_gen);
    request(NULL,"1",save_body,403);
    request(auth,"1",save_body,200);
    assert(rotor_settings_get(&saved)!=public_gen&&!strcmp(saved.password,"new-fixture-secret"));
    public_gen=rotor_settings_get(NULL);
    snprintf(save_body,sizeof save_body,"{\"action\":\"save\",\"generation\":%lu,\"fields\":{\"host\":\"192.0.2.20\",\"demo\":\"1\"}}",(unsigned long)public_gen);
    request(auth,"1",save_body,200);
    public_gen=rotor_settings_get(&saved);
    assert(!strcmp(saved.host,"192.0.2.20")&&saved.demo==1&&!strcmp(saved.password,"new-fixture-secret"));
    request(NULL,NULL,"{\"action\":\"stop\"}",403);
    request(NULL,"bad","{\"action\":\"target\",\"target\":15}",403);
    request_host="unrelated.invalid";
    request(NULL,"1","{\"action\":\"target\",\"target\":15}",403);
    request_host="192.0.2.50:80";
    hotspot=true;
    request(NULL,"1","{\"action\":\"target\",\"target\":15}",403);
    hotspot=false;
    assert(rotor_client_command_revision()==0&&noted==0&&ui_rotor_target()==0);
    default_login=true;
    request(NULL,"1","{\"action\":\"target\",\"target\":450}",200);
    default_login=false;
    request_host="rotor-knob.local";
    assert(ui_rotor_target()==450&&rotor_client_command_revision()==0);
    request(NULL,"1","{\"action\":\"target\",\"target\":451}",400);
    request(NULL,"1","{\"action\":\"target\",\"target\":0.5}",400);
    request(NULL,"1","{\"action\":\"target\",\"target\":-1}",400);
    request(NULL,"1","{\"action\":\"stop\\u0000go\"}",400);
    request(NULL,"1","{\"action\":\"stop\",\"action\":\"go\"}",400);
    request(NULL,"1","[]",400);
    cJSON *state=read_state();
    assert(!strcmp(cJSON_GetObjectItem(state,"version")->valuestring,ROTOR_TEST_VERSION));
    assert(number(state,"target")==450&&cJSON_IsNull(cJSON_GetObjectItem(state,"position_tenths")));
    assert(!cJSON_GetObjectItem(cJSON_GetObjectItem(state,"fields"),"password"));
    assert(cJSON_GetArraySize(cJSON_GetObjectItem(state,"favorites"))==10);
    uint32_t rev=number(state,"favorite_revision");gen=number(state,"generation");cJSON_Delete(state);
    char body[256];
    snprintf(body,sizeof body,"{\"action\":\"favorite\",\"slot\":9,\"name\":\"South\",\"target\":180,\"revision\":%lu}",(unsigned long)rev);
    request(NULL,"1",body,200);request(NULL,"1",body,409);
    assert(rotor_settings_load()==ESP_OK);
    state=read_state();assert(!strcmp(cJSON_GetObjectItem(cJSON_GetArrayItem(cJSON_GetObjectItem(state,"favorites"),9),"name")->valuestring,"South"));
    gen=number(state,"generation");cJSON_Delete(state);
    request(NULL,"1","{\"action\":\"export\",\"confirm\":true}",200);
    assert(rotor_client_command_revision()==0&&noted==0);
    snprintf(body,sizeof body,"{\"action\":\"go\",\"target\":450,\"generation\":%lu,\"web_session\":12345678,\"command_revision\":0}",(unsigned long)gen);
    request(NULL,"1",body,200);
    assert(noted==UI_ROTOR_GO&&rotor_client_command_revision()==1);
    request(NULL,"1",body,409);
    request(NULL,"1","{\"action\":\"stop\"}",200);
    assert(noted==UI_ROTOR_STOP&&rotor_client_command_revision()==2);
    request(NULL,"1",body,409);
    snprintf(body,sizeof body,"{\"action\":\"park\",\"generation\":%lu,\"web_session\":12345678,\"command_revision\":1}",(unsigned long)gen);
    request(NULL,"1",body,409);
    request(NULL,"1","{\"action\":\"go\",\"target\":450,\"generation\":1}",400);
    assert(rotor_settings_get(&config)==gen);
    config.demo=0;assert(rotor_settings_save(&config,gen)==ESP_OK);
    gen=rotor_settings_get(NULL);
    snprintf(body,sizeof body,"{\"action\":\"go\",\"target\":450,\"generation\":%lu,\"web_session\":12345678,\"command_revision\":2}",(unsigned long)gen);
    request(NULL,"1",body,409);assert(rotor_client_command_revision()==2);
    for(unsigned i=0;i<1000;++i){
        request(NULL,NULL,NULL,200);
        request(NULL,"1","{\"action\":\"save\",\"fields\":{\"demo\":\"1\"}}",403);
        request(NULL,"1","{\"action\":",400);
        request(NULL,"1","{\"action\":\"export\",\"confirm\":true}",200);
    }
    printf("PASS 4,000 repeated HTTP responses, zero outstanding allocations after each; peak %zu simultaneous allocations\n",web_peak);
    puts("PASS production HTTP handlers: public read/test/export/ordinary save, credential omission and Wi-Fi preservation, anonymous target/favorites/GO/STOP, protected mixed saves and recovery, CSRF and host checks, validation, replay and stale Live protection");
    return 0;
}
