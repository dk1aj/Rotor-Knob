# VFO-CFG RAM repair tool

This transient ESP32-S3 program is linked entirely into RAM and loaded with
`esptool load-ram`. It never writes the S3 flash and never formats the SD card. It mounts the built-in card
with the RF.Guru/Guition SDMMC pin assignment, renames `VFO-CFG` to the first
free name from `VFO-BK0` through `VFO-BK9`, verifies the rename and unmounts
the card.

After a hard reset, official MultiFlex sees that its former settings directory
is missing and enters the supported `KV_CARD_TROUBLE` state. The authenticated
web action `do=fresh` then recreates `VFO-CFG` from the settings retained in
NVS and allocates new 16 KiB KV files contiguously.
