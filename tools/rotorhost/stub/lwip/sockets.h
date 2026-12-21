#pragma once
#include <stdint.h>
#include <stddef.h>
#define AF_INET 2
#define SOCK_DGRAM 2
#define IPPROTO_UDP 17
#define SOL_SOCKET 1
#define SO_RCVTIMEO 1
#define SO_SNDTIMEO 2
#define INADDR_ANY 0
typedef unsigned socklen_t;
struct sockaddr { unsigned short sa_family; char sa_data[14]; };
struct sockaddr_in { unsigned short sin_family, sin_port; struct { uint32_t s_addr; } sin_addr; char padding[8]; };
#define socket fake_socket
#define bind fake_bind
#define sendto fake_sendto
#define recvfrom fake_recvfrom
#define setsockopt fake_setsockopt
#define close fake_close
int fake_socket(int domain, int type, int protocol);
int fake_bind(int fd, const struct sockaddr *a, socklen_t len);
int fake_sendto(int fd, const void *buf, size_t n, int flags, const struct sockaddr *a, socklen_t len);
int fake_recvfrom(int fd, void *buf, size_t n, int flags, struct sockaddr *a, socklen_t *len);
int fake_setsockopt(int fd, int level, int name, const void *value, socklen_t len);
int fake_close(int fd);
