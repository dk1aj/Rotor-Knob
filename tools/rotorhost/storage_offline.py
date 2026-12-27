"""Exercise the production NVS startup and queued writes without a card driver."""

import os
import subprocess
from pathlib import Path


FIXTURE = r'''
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int esp_err_t;
enum { ESP_OK, ESP_FAIL, ESP_ERR_INVALID_STATE, ESP_ERR_NO_MEM, ESP_ERR_NVS_NOT_ENOUGH_SPACE };
enum { KV_IN_NVS, KV_STORAGE_ERROR };
#define ESP_LOGI(...) ((void)0)
#define ESP_LOGW(...) ((void)0)
#define ESP_LOGE(...) ((void)0)
#define SOUND_US 600000000
#define RETRY_US 60000000

typedef struct { bool (*busy)(void); bool (*sound)(void); } kv_hooks_t;
typedef struct { bool wipe; bool safe; } kv_boot_t;
typedef struct { const char *name; } kv_ns_def_t;
typedef struct { uint8_t *p; size_t len; } kv_buf_t;
typedef struct {
    const kv_ns_def_t *def;
    int *mx, mxb;
    kv_buf_t val;
    int64_t c_us, dirty_us, retry_us;
    uint32_t gen, done, failed;
    bool scrub, urgent, force, asked, ro;
} kv_ns_t;
static kv_ns_t s_ns[1], *kv_all;
static const kv_ns_def_t KV_NS[] = {{ "vfo" }};
static const int KV_NS_N = 1;
static bool s_up;
static int kv_n;
static struct {
    kv_hooks_t hooks;
    int where;
    unsigned errors;
    bool nvs_full;
} kvg;
static unsigned reads, writes, worker_starts, shutdown_hooks;
static esp_err_t read_result, write_result;
static const uint8_t persisted[] = {0x21, 0x05, 0x04, 0x00, 'w','p','a','s','s','a','b','c',0};

static int64_t now_us(void) { return 2000; }
static int *xSemaphoreCreateRecursiveMutexStatic(int *lock) { return lock; }
static esp_err_t kvw_start(void) { worker_starts++; return ESP_OK; }
static void kv_restart(void) {}
static esp_err_t esp_register_shutdown_handler(void (*fn)(void))
{ assert(fn==kv_restart); shutdown_hooks++; return ESP_OK; }
static void kv_set_where(int where, const char *reason) { (void)reason; kvg.where=where; }
static const char *esp_err_to_name(esp_err_t err) { (void)err; return "mock storage status"; }
static void kv_lock(kv_ns_t *n) { assert(n->mx); }
static void kv_unlock(kv_ns_t *n) { assert(n->mx); }
static bool busy(void) { return false; }
static int kv_buf_copy(kv_buf_t *copy, const uint8_t *src, size_t len)
{
    copy->p=malloc(len ? len : 1);
    if (!copy->p) return -1;
    if (len) memcpy(copy->p,src,len);
    copy->len=len;
    return 0;
}
static void kv_buf_free(kv_buf_t *copy) { free(copy->p); }
static esp_err_t kvn_load(const kv_ns_def_t *def, kv_buf_t *out)
{
    assert(!strcmp(def->name,"vfo"));
    reads++;
    if (read_result != ESP_OK) return read_result;
    return kv_buf_copy(out,persisted,sizeof persisted) < 0 ? ESP_ERR_NO_MEM : ESP_OK;
}
static esp_err_t kvn_write(kv_ns_t *n, const uint8_t *records, size_t len, bool set, bool skip_identity)
{
    assert(n==kv_all && set && !skip_identity && len==sizeof persisted);
    assert(records!=n->val.p && !memcmp(records,n->val.p,len));
    writes++;
    return write_result;
}
#include "storage_functions.inc"

int main(int argc, char **argv)
{
    assert(argc==2);
    const bool fail=!strcmp(argv[1],"nvs-failure");
    read_result=fail ? ESP_FAIL : ESP_OK;
    assert(!kv_storage_ready());
    assert(kv_init(NULL,NULL)==read_result);
    assert(reads==1 && writes==0);
    assert(kv_storage_ready()!=fail && kv_all->ro==fail);
    if (!fail) {
        assert(worker_starts==1 && shutdown_hooks==1);
        assert(!memcmp(kv_all->val.p,persisted,sizeof persisted));
        kv_all->val.p[9]='d';
        kv_all->gen=1;
        kv_all->urgent=true;
        nvs_pass(kv_all,3000);
        assert(kv_all->done==1 && writes==1);
        kv_all->gen=2;
        write_result=ESP_ERR_NVS_NOT_ENOUGH_SPACE;
        nvs_pass(kv_all,4000);
        assert(kv_all->done==1 && kv_all->failed==2 && kvg.nvs_full && kvg.errors==1);
        kv_buf_free(&kv_all->val);
    } else {
        assert(worker_starts==0 && shutdown_hooks==0 && kvg.where==KV_STORAGE_ERROR);
    }
    printf("PASS %s: internal startup and persistence with no card interface linked\n",argv[1]);
}
'''


def main():
    root = Path(__file__).resolve().parents[2]
    build = Path(os.environ.get("ROTOR_BUILD_DIR", root / "build_rotorknob")).resolve()
    build.mkdir(parents=True, exist_ok=True)
    core = (root / "components/kvstore/kv.c").read_text(encoding="utf-8")
    writer = (root / "components/kvstore/kv_writer.c").read_text(encoding="utf-8")
    init_start = core.index("bool kv_storage_ready(void)")
    pass_start = writer.index("static void nvs_pass(")
    functions = core[init_start:core.index("#else\nesp_err_t kv_card_formatted", init_start)]
    functions += writer[pass_start:writer.index("static void pass(", pass_start)]
    (build / "storage_functions.inc").write_text(functions, encoding="utf-8")
    fixture = build / "storage_offline.c"
    fixture.write_text(FIXTURE, encoding="utf-8")
    executable = build / "storage-offline.exe"
    subprocess.run(["gcc", "-std=c11", "-DVFO_RADIO_ROTORKNOB=1",
                    str(fixture), "-o", str(executable)], check=True)
    for mode in ("no SD", "unreadable SD", "nvs-failure"):
        subprocess.run([executable, mode], check=True)


if __name__ == "__main__":
    main()
