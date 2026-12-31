/* SPDX-License-Identifier: Apache-2.0 */
#include "traefik_forwardauth_response_companion.h"
#include "connectors/profile_registry.h"

int msconnector_traefik_forwardauth_response_companion_init(
    msconnector_traefik_forwardauth_response_companion *companion,
    const char *socket_path,
    uint64_t ttl_ms)
{
    return msconnector_profile_registry_find("traefik-forwardauth") != NULL &&
        msconnector_response_companion_service_init(companion, socket_path,
            MSCONNECTOR_TRAEFIK_FORWARDAUTH_COMPANION_SOCKET, ttl_ms);
}

int msconnector_traefik_forwardauth_response_companion_set_limits(
    msconnector_traefik_forwardauth_response_companion *companion,
    size_t max_header_count,
    size_t max_header_bytes)
{
    return msconnector_response_companion_service_set_limits(companion,
        max_header_count, max_header_bytes);
}
