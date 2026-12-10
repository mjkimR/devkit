"""Top-level configuration tables of removed features, accepted unread, and the notice that reports one."""

from devkit.advisory import Level

from devkit_dist.base.errors import ConfigError

# The tables of removed features (maintenance history, shared artifacts): a configuration that still has one keeps
# working, the table is never read and each one is reported with ``CONFIG_TABLE_DEPRECATED``.
DEPRECATED_TABLES = ("maintenance", "shared")


class ConfigTableDeprecatedNotice(ConfigError):
    """A ``DEPRECATED_TABLES`` table is present in a configuration file; never raised.

    ``devkit sync``, ``devkit status`` and ``devkit config show`` return one per table and file under ``notices``.
    A notice changes no exit code, not even under ``--strict``.
    """

    code = "CONFIG_TABLE_DEPRECATED"
    level = Level.NOTICE
    fix = "Remove the deprecated table from the configuration file"

    @classmethod
    def of(cls, table: str, path: str) -> "ConfigTableDeprecatedNotice":
        """The notice for ``[table]`` in ``path``, a workspace-relative configuration file."""
        return cls(
            f"{path}: the [{table}] table belongs to a removed devkit feature and is ignored",
            fix=f"Remove the [{table}] table from {path}",
            target_files=[path],
        )
