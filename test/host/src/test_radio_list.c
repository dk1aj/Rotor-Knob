/* radio.h's radio_list_item(): names in the shared diagnostics interface. */
#include "tiny.h"
#include "radio.h"

T_MAIN({
    CASE("items");
    char v[8];
    const char *l = "ANT1,ANT2,RX_A,RX_B,XVTA,XVTB";
    CHECK(radio_list_item(l, 0, v, sizeof v));
    CHECK_STR(v, "ANT1");
    CHECK(radio_list_item(l, 2, v, sizeof v));
    CHECK_STR(v, "RX_A");
    CHECK(radio_list_item(l, 5, v, sizeof v));
    CHECK_STR(v, "XVTB");
    CHECK(!radio_list_item(l, 6, v, sizeof v));
    CHECK_STR(v, "");
    CHECK(!radio_list_item(l, -1, v, sizeof v));
    CHECK(!radio_list_item("", 0, v, sizeof v));
    CHECK(!radio_list_item(NULL, 0, v, sizeof v));

    CASE("cut to fit");
    char s[4];
    CHECK(radio_list_item("LONGNAME,B", 0, s, sizeof s));
    CHECK_STR(s, "LON");
    CHECK(radio_list_item("LONGNAME,B", 1, s, sizeof s));
    CHECK_STR(s, "B");

    CASE("empty names skipped");
    const char *e = ",ANT1,,ANT2,";
    CHECK(radio_list_item(e, 0, v, sizeof v));
    CHECK_STR(v, "ANT1");
    CHECK(radio_list_item(e, 1, v, sizeof v));
    CHECK_STR(v, "ANT2");
    CHECK(!radio_list_item(e, 2, v, sizeof v));
    CHECK(radio_list_item(l, 1, v, sizeof v));
    CHECK_STR(v, "ANT2");
    CHECK(radio_list_item(l, 3, v, sizeof v));
    CHECK_STR(v, "RX_B");
    CHECK(radio_list_item(l, 4, v, sizeof v));
    CHECK_STR(v, "XVTA");
})
