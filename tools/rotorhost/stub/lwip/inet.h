#pragma once
#include <stdint.h>
static inline uint16_t htons(uint16_t n) { return (uint16_t)((n >> 8) | (n << 8)); }
static inline uint32_t htonl(uint32_t n) { return (n >> 24) | ((n >> 8) & 0xff00u) | ((n << 8) & 0xff0000u) | (n << 24); }
