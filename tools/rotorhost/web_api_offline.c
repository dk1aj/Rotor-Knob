/* SPDX-License-Identifier: Apache-2.0
 * Host exercise of the verbatim auth and Rotor HTTP handlers. The existing
 * deterministic NVS/UDP host substitutes are shared with firmware_offline.c.
 * No firmware, hardware or network connection is used by this executable. */
#define main firmware_offline_main
#include "firmware_offline.c"
#undef main
#include "rotor.h"
#include "cJSON.h"
#include <stdlib.h>

enum { HTTP_GET, HTTP_POST };
enum { HTTPD_400_BAD_REQUEST=400, HTTPD_500_INTERNAL_SERVER_ERROR=500 };
typedef struct {
    int method, status;
    const char *uri, *auth, *csrf, *body;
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
#define RADIOS_URIS 0
#define BT_URIS 3
#define ROTOR_URIS 2
static bool default_login;
static bool hotspot;
static uint16_t selected;
static unsigned noted;
static uint32_t rotor_web_session=12345678;
#include "web_resources.inc"
#define MALLOC_CAP_INTERNAL 1
#define MALLOC_CAP_SPIRAM 2
static size_t heap_caps_get_free_size(int caps) { (void)caps; return 1000; }
static size_t heap_caps_get_total_size(int caps) { (void)caps; return 2000; }
static size_t heap_caps_get_minimum_free_size(int caps) { (void)caps; return 900; }
static const struct { char version[32]; } app={ROTOR_TEST_VERSION};
#define esp_app_get_description() (&app)
typedef enum { UI_ROTOR_NONE, UI_ROTOR_GO, UI_ROTOR_STOP, UI_ROTOR_PARK, UI_ROTOR_CONFIG } ui_rotor_action_t;
static uint16_t ui_rotor_target(void) { return selected; }
static bool ui_rotor_select_target(uint16_t target)
{ if(target>ROTOR_MECH_MAX_DEG)return false; selected=target; return true; }
static void ui_rotor_note_command(ui_rotor_action_t action) { noted=action; }

const char *net_prov_web_user(void) { return "operator"; }
const char *net_prov_web_pass(void) { return "fixture-pass"; }
bool net_prov_web_is_default(void) { return default_login; }
static void client_addr(httpd_req_t *r,char *a,size_t len,bool *usb)
{ (void)r; if(len)a[0]=0; *usb=false; }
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
    const char *value=!strcmp(name,"Authorization")?r->auth:!strcmp(name,"X-Rotor-Request")?r->csrf:NULL;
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
#include "web_handlers.inc"

/* Other endpoints are registered by the real webcfg_start, but their
 * unrelated implementations are outside the route regression. */
#define UNUSED_ROUTE(name) static esp_err_t name(httpd_req_t *r) { (void)r; return ESP_OK; }
UNUSED_ROUTE(status_get)
UNUSED_ROUTE(config_get)
UNUSED_ROUTE(config_post)
UNUSED_ROUTE(ota_get)
UNUSED_ROUTE(ota_post)
UNUSED_ROUTE(ota_upload_post)
UNUSED_ROUTE(reboot_post)
UNUSED_ROUTE(card_post)
UNUSED_ROUTE(coredump_get)
UNUSED_ROUTE(report_get)
UNUSED_ROUTE(screenshot_get)
UNUSED_ROUTE(tz_get)
UNUSED_ROUTE(radio_get)
UNUSED_ROUTE(radio_set)
UNUSED_ROUTE(bt_get_h)
UNUSED_ROUTE(bt_post_h)
UNUSED_ROUTE(bt_update_h)
UNUSED_ROUTE(radio_endpoint)
UNUSED_ROUTE(scan_get)
UNUSED_ROUTE(join_post)
UNUSED_ROUTE(join_get)
UNUSED_ROUTE(wifi_get_h)
UNUSED_ROUTE(wifi_post_h)
#undef UNUSED_ROUTE
bool net_prov_ap_active(void) { return hotspot; }
/* CMake selects clock_client for rotorknob. It is always ready and supplies
 * no additional web routes when ROTOR_KNOB_NO_CLOCK_WEB is defined. */
static bool radio_is_ready(void) { return true; }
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
    assert(err==ESP_OK&&r.status==expected);return r;
}
static void check_routes(void)
{
    assert(webcfg_start()==ESP_OK && server.count==server.max);
    httpd_req_t r=route_request("/",HTTP_GET,NULL,401);
    assert(strstr(r.auth_challenge,"Basic realm="));
    r=route_request("/config",HTTP_GET,NULL,401);
    assert(strstr(r.auth_challenge,"Basic realm="));
    r=route_request("/",HTTP_GET,"Basic YmFkOmJh",401);
    r=route_request("/",HTTP_GET,auth,200);
    if(r.sent==radio_html_start)fprintf(stderr,"ROUTING REGRESSION: authenticated root returned legacy radio.html (%zu bytes) while clock_client is ready\n",r.sent_len);
    assert(r.sent==dashboard_html_gz_start && r.sent_len==sizeof asset_dashboard_html_gz);
    assert(!strcmp(r.content_type,"text/html; charset=utf-8") && !strcmp(r.encoding,"gzip"));
    assert(!strcmp(r.cache,"no-store") && !strcmp(r.nosniff,"nosniff") && strstr(r.csp,"frame-ancestors 'none'"));
    assert((unsigned char)r.sent[0]==0x1f && (unsigned char)r.sent[1]==0x8b);
    r=route_request("/?refresh=1",HTTP_GET,auth,200);
    assert(r.sent==dashboard_html_gz_start);
    r=route_request("/config",HTTP_GET,auth,200);
    assert(r.sent==rotor_html_start && r.sent_len==sizeof asset_rotor_html-1);
    assert(!strcmp(r.content_type,"text/html") && !r.encoding[0] && !strcmp(r.cache,"no-store") && !strcmp(r.frame,"DENY"));
    route_request("/radio",HTTP_GET,auth,404);
    route_request("/api/radio",HTTP_GET,auth,404);
    route_request("/api/radio/set",HTTP_GET,auth,404);
    route_request("/api/radio/set",HTTP_POST,auth,404);
    default_login=true;
    r=route_request("/",HTTP_GET,auth,200);
    assert(r.sent==rotor_html_start && !r.encoding[0]);
    r=route_request("/config",HTTP_GET,auth,200);
    assert(r.sent==rotor_html_start);
    route_request("/api/rotor",HTTP_GET,auth,403);
    default_login=false;
    hotspot=true;
    r=route_request("/",HTTP_GET,NULL,200);
    assert(r.sent==portal_html_start && !strcmp(r.cache,"no-store"));
    r=route_request("/radio",HTTP_GET,auth,302);
    assert(!strcmp(r.location,"http://192.168.4.1/"));
    hotspot=false;
    puts("PASS production route registration: authenticated gzip dashboard, settings HTML, no legacy radio routes, password setup and captive portal");
}
static httpd_req_t request(const char *authorization,const char *csrf,const char *body,int expected)
{
    httpd_req_t r={.method=body?HTTP_POST:HTTP_GET,.status=200,.uri="/api/rotor",
                   .auth=authorization,.csrf=csrf,.body=body,.content_len=body?strlen(body):0};
    esp_err_t err=body?rotor_post(&r):rotor_get(&r);
    if(err!=ESP_OK||r.status!=expected)fprintf(stderr,"HTTP expected %d got %d: %s\n",expected,r.status,r.response);
    assert(err==ESP_OK&&r.status==expected);
    return r;
}
static cJSON *read_state(void)
{
    httpd_req_t r=request(auth,NULL,NULL,200);
    cJSON *json=cJSON_Parse(r.response);assert(json);
    return json;
}
static unsigned number(const cJSON *obj,const char *key)
{ const cJSON *v=cJSON_GetObjectItemCaseSensitive(obj,key);assert(cJSON_IsNumber(v));return (unsigned)v->valuedouble; }

int main(void)
{
    check_routes();
    assert(rotor_settings_load()==ESP_OK);
    rotor_config_t config;uint32_t gen=rotor_settings_get(&config);
    config.demo=1;assert(rotor_settings_save(&config,gen)==ESP_OK);
    assert(rotor_client_start()==ESP_OK);
    request(NULL,NULL,NULL,401);
    request("Basic YmFkOmJh",NULL,NULL,401);
    request(NULL,"1","{\"action\":\"stop\"}",401);
    request(auth,NULL,"{\"action\":\"stop\"}",403);
    request(auth,"bad","{\"action\":\"target\",\"target\":15}",403);
    default_login=true;request(auth,NULL,NULL,403);request(auth,"1","{\"action\":\"stop\"}",403);default_login=false;
    assert(rotor_client_command_revision()==0&&noted==0&&selected==0);
    request(auth,"1","{\"action\":\"target\",\"target\":450}",200);
    assert(selected==450&&rotor_client_command_revision()==0);
    request(auth,"1","{\"action\":\"target\",\"target\":451}",400);
    request(auth,"1","{\"action\":\"target\",\"target\":0.5}",400);
    request(auth,"1","{\"action\":\"target\",\"target\":-1}",400);
    request(auth,"1","{\"action\":\"stop\\u0000go\"}",400);
    request(auth,"1","{\"action\":\"stop\",\"action\":\"go\"}",400);
    request(auth,"1","[]",400);
    cJSON *state=read_state();
    assert(!strcmp(cJSON_GetObjectItem(state,"version")->valuestring,ROTOR_TEST_VERSION));
    assert(number(state,"target")==450&&cJSON_IsNull(cJSON_GetObjectItem(state,"position_tenths")));
    assert(!cJSON_GetObjectItem(cJSON_GetObjectItem(state,"fields"),"password"));
    assert(cJSON_GetArraySize(cJSON_GetObjectItem(state,"favorites"))==10);
    uint32_t rev=number(state,"favorite_revision");gen=number(state,"generation");cJSON_Delete(state);
    char body[256];
    snprintf(body,sizeof body,"{\"action\":\"favorite\",\"slot\":9,\"name\":\"South\",\"target\":180,\"revision\":%lu}",(unsigned long)rev);
    request(auth,"1",body,200);request(auth,"1",body,409);
    assert(rotor_settings_load()==ESP_OK);
    state=read_state();assert(!strcmp(cJSON_GetObjectItem(cJSON_GetArrayItem(cJSON_GetObjectItem(state,"favorites"),9),"name")->valuestring,"South"));
    gen=number(state,"generation");cJSON_Delete(state);
    request(auth,"1","{\"action\":\"export\",\"confirm\":true}",200);
    assert(rotor_client_command_revision()==0&&noted==0);
    snprintf(body,sizeof body,"{\"action\":\"go\",\"target\":450,\"generation\":%lu,\"web_session\":12345678,\"command_revision\":0}",(unsigned long)gen);
    request(auth,"1",body,200);
    assert(noted==UI_ROTOR_GO&&rotor_client_command_revision()==1);
    request(auth,"1",body,409);
    request(auth,"1","{\"action\":\"stop\"}",200);
    assert(noted==UI_ROTOR_STOP&&rotor_client_command_revision()==2);
    request(auth,"1",body,409);
    snprintf(body,sizeof body,"{\"action\":\"park\",\"generation\":%lu,\"web_session\":12345678,\"command_revision\":1}",(unsigned long)gen);
    request(auth,"1",body,409);
    request(auth,"1","{\"action\":\"go\",\"target\":450,\"generation\":1}",400);
    config.demo=0;assert(rotor_settings_save(&config,gen)==ESP_OK);
    gen=rotor_settings_get(NULL);
    snprintf(body,sizeof body,"{\"action\":\"go\",\"target\":450,\"generation\":%lu,\"web_session\":12345678,\"command_revision\":2}",(unsigned long)gen);
    request(auth,"1",body,409);assert(rotor_client_command_revision()==2);
    puts("PASS production HTTP handlers: Basic auth, forced password, CSRF, strict JSON, shared target, favorites and persisted revision, credentials omitted, explicit GO/STOP, duplicate/delayed command rejected, stale Live rejected");
    return 0;
}
