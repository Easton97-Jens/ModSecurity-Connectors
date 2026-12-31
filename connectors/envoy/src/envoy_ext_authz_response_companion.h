/* SPDX-License-Identifier: Apache-2.0 */
#ifndef MSCONNECTOR_ENVOY_EXT_AUTHZ_RESPONSE_COMPANION_H
#define MSCONNECTOR_ENVOY_EXT_AUTHZ_RESPONSE_COMPANION_H

#include <stddef.h>
#include <stdint.h>

#include "common/runtime/response_companion_service.h"

#ifdef __cplusplus
extern "C" {
#endif

#define MSCONNECTOR_ENVOY_EXT_AUTHZ_COMPANION_SOCKET \
    "/run/modsecurity/envoy-ext-authz-companion.sock"

typedef msconnector_response_companion_service
    msconnector_envoy_ext_authz_response_companion;

int msconnector_envoy_ext_authz_response_companion_init(
    msconnector_envoy_ext_authz_response_companion *companion,
    const char *socket_path,
    uint64_t ttl_ms);
int msconnector_envoy_ext_authz_response_companion_set_limits(
    msconnector_envoy_ext_authz_response_companion *companion,
    size_t max_header_count,
    size_t max_header_bytes);

#ifdef __cplusplus
}
#endif

#endif
