/* SPDX-License-Identifier: Apache-2.0 */
#ifndef MSCONNECTOR_TRAEFIK_FORWARDAUTH_RESPONSE_COMPANION_H
#define MSCONNECTOR_TRAEFIK_FORWARDAUTH_RESPONSE_COMPANION_H

#include <stddef.h>
#include <stdint.h>

#include "common/runtime/response_companion_service.h"

#ifdef __cplusplus
extern "C" {
#endif

#define MSCONNECTOR_TRAEFIK_FORWARDAUTH_COMPANION_SOCKET \
    "/run/modsecurity/traefik-forwardauth-companion.sock"

typedef msconnector_response_companion_service
    msconnector_traefik_forwardauth_response_companion;

int msconnector_traefik_forwardauth_response_companion_init(
    msconnector_traefik_forwardauth_response_companion *companion,
    const char *socket_path,
    uint64_t ttl_ms);
int msconnector_traefik_forwardauth_response_companion_set_limits(
    msconnector_traefik_forwardauth_response_companion *companion,
    size_t max_header_count,
    size_t max_header_bytes);

#ifdef __cplusplus
}
#endif

#endif
