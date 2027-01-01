/* SPDX-License-Identifier: Apache-2.0 */
#ifndef MSCONNECTOR_LATE_INTERVENTION_H
#define MSCONNECTOR_LATE_INTERVENTION_H

#include "msconnector/options.h"

#ifdef __cplusplus
extern "C" {
#endif
/*
 * Common late-intervention decision model.  It models only host-observed
 * protocol/lifecycle facts; connectors retain ownership of transport calls.
 */
typedef enum msconnector_late_intervention_action {
    MSCONNECTOR_LATE_INTERVENTION_LOG_ONLY = 0,
    MSCONNECTOR_LATE_INTERVENTION_DENY_IF_POSSIBLE = 1,
    MSCONNECTOR_LATE_INTERVENTION_ABORT_CONNECTION = 2
} msconnector_late_intervention_action;

typedef struct msconnector_late_intervention_policy {
    msconnector_late_intervention_action default_action;
    msconnector_late_intervention_action strict_action;
} msconnector_late_intervention_policy;

void msconnector_late_intervention_policy_init(msconnector_late_intervention_policy *policy);
/* Off and Strict end a response whose headers are already sent. Safe completes
 * it and only records the intervention. */
int msconnector_phase4_mode_ends_late_response(enum msconnector_phase4_mode mode);
const char *msconnector_late_intervention_action_name(msconnector_late_intervention_action action);
msconnector_late_intervention_action msconnector_late_intervention_resolve(const msconnector_late_intervention_policy *policy, int response_headers_committed, int response_body_started, int strict_mode);
#ifdef __cplusplus
}
#endif
#endif
