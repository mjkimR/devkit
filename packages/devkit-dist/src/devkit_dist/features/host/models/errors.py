"""Stable advisories for host configuration and hook dispatch."""

from devkit.advisory import Actor, AdvisoryError, Retry

from devkit_dist.features.project.models.invocation import devkit_command
from devkit_dist.features.project.models.receipt import SYNC_COMMAND


class HostError(AdvisoryError):
    actor = Actor.DEVELOPER
    retry = Retry.AFTER_FIX


class HookDefinitionError(HostError):
    code = "HOST_HOOK_INVALID"
    input_error = True
    fix = f"Correct the hook definition in [TARGET], then run `{SYNC_COMMAND}`"


class HostConfigError(HostError):
    code = "HOST_CONFIG_INVALID"
    fix = f"Correct the host configuration in [TARGET], then run `{SYNC_COMMAND}`"


class HookConflictError(HostError):
    code = "HOST_HOOK_CONFLICT"
    guardrail = True
    fix = f"Restore the receipt-recorded hook entries in [TARGET], preserve other entries, then run `{SYNC_COMMAND}`"


class HookDispatchError(HostError):
    code = "HOST_HOOK_DISPATCH_FAILED"
    fix = (
        f"Run `{devkit_command('host status --format json')}`"
        " and correct the installation or handler problem it reports"
    )


class HookMissingError(HostError):
    code = "HOST_HOOK_MISSING"
    fix = f"Run `{SYNC_COMMAND}` to restore the missing host hook configuration"
