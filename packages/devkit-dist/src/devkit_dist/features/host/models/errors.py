"""Stable advisories for host configuration and hook dispatch."""

from devkit.advisory import Actor, AdvisoryError, Retry

from devkit_dist.base.invocation import devkit_command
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
        "Read this warning for a handler or event problem and correct the handler or its environment; for a"
        f" registration problem, run `{devkit_command('status')}` and correct what it reports under host_hooks and"
        " errors"
    )


class HookMissingError(HostError):
    code = "HOST_HOOK_MISSING"
    fix = f"Run `{SYNC_COMMAND}` to restore the missing host hook configuration"
