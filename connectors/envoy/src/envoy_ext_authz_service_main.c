/* SPDX-License-Identifier: Apache-2.0 */
#include "envoy_modsecurity_mapper.h"
#include "envoy_ext_authz_response_companion.h"

#include "common/runtime/http_authorization_service.h"
#include "common/runtime/msconnector_runtime.h"
#include "connectors/profile_registry.h"

#include <stdlib.h>

static msconnector_envoy_ext_authz_response_companion envoy_response_companion;
static int envoy_response_companion_ready;

/* The default remains the deployment-private /run binding.  The explicit
 * override exists for an isolated, owner-only runtime root (for example the
 * local harness); the companion initializer and Common transport reject an
 * unsafe path or parent instead of falling back to a public socket. */
static const char *envoy_response_companion_socket(void)
{
    const char *configured = getenv("MSCONNECTOR_ENVOY_EXT_AUTHZ_COMPANION_SOCKET");
    return configured != NULL && configured[0] != '\0' ? configured : NULL;
}

static int envoy_handoff_response_companion(
    const msconnector_runtime_response_companion_handoff *handoff)
{
    const msconnector_runtime *runtime = handoff->runtime;
    msconnector_envoy_ext_authz_response_companion *companion = handoff->userdata;

    if (runtime == NULL || companion == NULL) {
        return 0;
    }
    if (!envoy_response_companion_ready) {
        if (!msconnector_envoy_ext_authz_response_companion_init(companion,
                envoy_response_companion_socket(),
                msconnector_runtime_response_companion_ttl_ms(runtime))) {
            return 0;
        }
        if (!msconnector_envoy_ext_authz_response_companion_set_limits(companion,
                msconnector_runtime_header_count_limit(runtime),
                msconnector_runtime_total_header_limit(runtime))) {
            return 0;
        }
        if (!msconnector_response_companion_service_configure(companion, runtime,
                handoff->error)) {
            return 0;
        }
        envoy_response_companion_ready = 1;
    }
    return msconnector_response_companion_service_handoff(companion, "envoy",
        handoff);
}

static int envoy_shutdown_response_companion(void *userdata,
    msconnector_error *error)
{
    msconnector_envoy_ext_authz_response_companion *companion = userdata;

    if (companion == NULL || !envoy_response_companion_ready) {
        return 1;
    }
    return msconnector_response_companion_service_shutdown(companion, error);
}

static const msconnector_http_authorization_profile envoy_ext_authz_profile = {
    .connector_name = "envoy",
    .integration_mode = "ext_authz",
    .transaction_profile = NULL,
    /* The HTTP request target carries Envoy's path and query. */
    .original_uri_headers = NULL,
    .original_uri_header_count = 0U,
    .map_request = envoy_modsecurity_map_request,
    .map_response = envoy_modsecurity_map_response,
    .handoff_response_companion = envoy_handoff_response_companion,
    .response_companion_userdata = &envoy_response_companion,
    .revoke_response_companion = msconnector_response_companion_service_revoke,
    .shutdown_response_companion = envoy_shutdown_response_companion,
    .terminal_response_marker_header = "x-msconnector-terminal-authz",
    .terminal_response_marker_value = "1"
};

int main(int argc, char **argv)
{
    msconnector_http_authorization_profile profile = envoy_ext_authz_profile;
    const msconnector_transaction_profile *registered_profile =
        msconnector_profile_registry_find("envoy-ext-authz");
    static msconnector_transaction_profile transaction_profile;

    if (registered_profile == NULL) {
        return 1;
    }
    transaction_profile = *registered_profile;
    /* The classic MRC1 observer can only log a post-commit intervention. */
    transaction_profile.strict_post_commit_action = 0;
    profile.transaction_profile = &transaction_profile;
    return msconnector_http_authorization_service_main(
        argc,
        argv,
        &profile);
}
