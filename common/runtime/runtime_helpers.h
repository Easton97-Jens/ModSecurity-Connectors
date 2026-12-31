/* SPDX-License-Identifier: Apache-2.0 */
#ifndef MSCONNECTOR_RUNTIME_HELPERS_H
#define MSCONNECTOR_RUNTIME_HELPERS_H

#include <stddef.h>
#include <stdint.h>
#include <time.h>

/* Monotonic clock in milliseconds, or 0 when the clock is not available. */
static inline uint64_t msconnector_monotonic_ms(void)
{
    struct timespec now;

    if (clock_gettime(CLOCK_MONOTONIC, &now) != 0 || now.tv_sec < 0) {
        return 0U;
    }
    return (uint64_t)now.tv_sec * UINT64_C(1000) +
        (uint64_t)now.tv_nsec / UINT64_C(1000000);
}

/* Length of value, but never more than maximum. NULL counts as empty. */
static inline size_t msconnector_bounded_text_size(const char *value, size_t maximum)
{
    size_t size = 0U;

    if (value == NULL) {
        return 0U;
    }
    while (size < maximum && value[size] != '\0') {
        ++size;
    }
    return size;
}

#endif
