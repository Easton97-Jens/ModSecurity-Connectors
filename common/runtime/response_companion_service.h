/* SPDX-License-Identifier: Apache-2.0 */
#ifndef MSCONNECTOR_RESPONSE_COMPANION_SERVICE_H
#define MSCONNECTOR_RESPONSE_COMPANION_SERVICE_H

#include <stddef.h>
#include <stdint.h>
#include <string.h>

#include "common/runtime/http_authorization_service.h"
#include "common/runtime/msconnector_runtime.h"
#include "common/runtime/response_companion_transport.h"

/*
 * Response companion of an HTTP authorization service. The host adapters own
 * the default socket path, the profile and the flag that tells whether the
 * companion is ready; everything else is the same for every such service.
 * Correlation, state transitions and response processing live in the
 * opaque-handle MRC1 transport.
 */
#define MSCONNECTOR_RESPONSE_COMPANION_SERVICE_SOCKET_SIZE 108U

typedef struct msconnector_response_companion_service {
    msconnector_runtime_response_companion_registry runtime_transactions;
    msconnector_response_companion_transport transport;
    int transport_initialized;
    int transport_ready;
    uint64_t ttl_ms;
    size_t max_header_count;
    size_t max_header_bytes;
    char socket_path[MSCONNECTOR_RESPONSE_COMPANION_SERVICE_SOCKET_SIZE];
} msconnector_response_companion_service;

/* An absolute path without line breaks and without ".." components. */
static inline int msconnector_response_companion_service_safe_socket_path(
    const char *path)
{
    size_t length;

    if (path == NULL || path[0] != '/' || strpbrk(path, "\r\n") != NULL) {
        return 0;
    }
    length = strlen(path);
    return length < MSCONNECTOR_RESPONSE_COMPANION_SERVICE_SOCKET_SIZE &&
        strstr(path, "/../") == NULL &&
        (length < 3U || strcmp(path + length - 3U, "/..") != 0);
}

static inline int msconnector_response_companion_service_init(
    msconnector_response_companion_service *companion,
    const char *socket_path, const char *default_socket_path, uint64_t ttl_ms)
{
    const char *selected = socket_path == NULL || socket_path[0] == '\0' ?
        default_socket_path : socket_path;

    if (companion == NULL || ttl_ms == 0U ||
        !msconnector_response_companion_service_safe_socket_path(selected)) {
        return 0;
    }
    memset(companion, 0, sizeof(*companion));
    msconnector_runtime_response_companion_registry_init(
        &companion->runtime_transactions);
    /* safe_socket_path() bounds the length below the buffer size. */
    memcpy(companion->socket_path, selected, strlen(selected) + 1U);
    companion->ttl_ms = ttl_ms;
    companion->max_header_count = MSCONNECTOR_MAX_HEADER_COUNT;
    companion->max_header_bytes = MSCONNECTOR_MAX_TOTAL_HEADER_BYTES;
    return 1;
}

static inline int msconnector_response_companion_service_set_limits(
    msconnector_response_companion_service *companion,
    size_t max_header_count, size_t max_header_bytes)
{
    if (companion == NULL || max_header_count == 0U || max_header_bytes == 0U) {
        return 0;
    }
    companion->max_header_count = max_header_count;
    companion->max_header_bytes = max_header_bytes;
    return 1;
}

static inline int msconnector_response_companion_service_configure(
    msconnector_response_companion_service *companion,
    const msconnector_runtime *runtime, msconnector_error *error)
{
    return msconnector_runtime_response_companion_registry_configure(
        &companion->runtime_transactions,
        msconnector_runtime_response_companion_pending_limit(runtime),
        msconnector_runtime_response_companion_total_limit(runtime), error);
}

/* Starts the transport on first use and hands the transaction over to it. */
static inline int msconnector_response_companion_service_handoff(
    msconnector_response_companion_service *companion, const char *connector_name,
    const msconnector_runtime_response_companion_handoff *handoff)
{
    const size_t configured_timeout =
        msconnector_runtime_late_intervention_timeout_ms(handoff->runtime);
    const msconnector_response_companion_transport_options options = {
        connector_name, companion->socket_path, companion->max_header_count,
        companion->max_header_bytes,
        configured_timeout == 0U ?
            MSCONNECTOR_RESPONSE_COMPANION_TRANSPORT_DEFAULT_TIMEOUT_MS :
            configured_timeout};

    if (!msconnector_response_companion_transport_ensure_started(
            &companion->transport, &companion->runtime_transactions,
            &companion->transport_initialized, &companion->transport_ready,
            &options, handoff->error)) {
        return 0;
    }
    return msconnector_runtime_response_companion_handoff_with_handle(
        &companion->runtime_transactions, handoff->transaction, companion->ttl_ms,
        handoff->response_handle, handoff->error);
}

static inline int msconnector_response_companion_service_shutdown(
    msconnector_response_companion_service *companion, msconnector_error *error)
{
    if (companion->transport_ready &&
        !msconnector_response_companion_transport_stop(&companion->transport, error)) {
        return 0;
    }
    return msconnector_runtime_response_companion_registry_shutdown(
        &companion->runtime_transactions, error);
}

/* Matches the revoke_response_companion callback of an authorization profile. */
static inline int msconnector_response_companion_service_revoke(void *userdata,
    const char *response_handle, msconnector_error *error)
{
    msconnector_response_companion_service *companion = userdata;

    return companion != NULL && msconnector_runtime_response_companion_revoke_handle(
        &companion->runtime_transactions, response_handle, error);
}

#endif
