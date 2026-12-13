from collections.abc import Generator
from contextlib import contextmanager
from os import PathLike
from typing import Any, type_check_only
from unittest.mock import Mock

from .config import Config, DataProxy
from .runners import Result

class Context(DataProxy):
    command_prefixes: list[str]
    command_cwds: list[str]
    remainder: str

    def __init__(self, config: Config | None = ..., remainder: str = ...) -> None: ...
    @property
    def config(self) -> Config: ...
    @config.setter
    def config(self, value: Config) -> None: ...
    def run(self, command: str, **kwargs: Any) -> Result: ...
    def sudo(self, command: str, **kwargs: Any) -> Result: ...
    @contextmanager
    def prefix(self, command: str) -> Generator[None]: ...
    @property
    def cwd(self) -> str: ...
    @contextmanager
    def cd(self, path: PathLike[str] | str) -> Generator[None]: ...

# What `MockContext.run` and `.sudo` are at runtime: `__init__` replaces each method it was given
# results for with `Mock(wraps=...)`. Declaring them as methods, as invoke's source reads, rejects
# `c.run.assert_called_once_with(...)`, which is the reason a test builds a MockContext at all.
# Exists for type checkers only. The one inaccuracy: a method given no results stays a plain method
# at runtime, and calling it raises NotImplementedError anyway.
#
# The call records are typed too, because typeshed's are `Any` all the way down: `call_args_list[0][0][0]`
# is how a test reads back the command, and it has to be a `str` under a checker that reports `Any`.
@type_check_only
class _Invocation(tuple[tuple[str, ...], dict[str, object]]):
    @property
    def args(self) -> tuple[str, ...]: ...
    @property
    def kwargs(self) -> dict[str, object]: ...

@type_check_only
class _MockedMethod(Mock):
    call_args: _Invocation  # pyright: ignore[reportIncompatibleVariableOverride]
    call_args_list: list[_Invocation]  # pyright: ignore[reportIncompatibleVariableOverride]
    def __call__(self, *args: Any, **kwargs: Any) -> Result: ...

class MockContext(Context):
    def __init__(self, config: Config | None = ..., **kwargs: Any) -> None: ...
    # Properties, not plain annotations: `Mock` derives from `Any` in typeshed, so pyright takes a
    # class attribute of this type for a possible descriptor and reads it back as `Any`. The setters
    # keep `c.run = Mock(...)` legal.
    @property
    def run(self) -> _MockedMethod: ...
    @run.setter
    def run(self, value: Mock) -> None: ...  # pyright: ignore[reportIncompatibleMethodOverride]
    @property
    def sudo(self) -> _MockedMethod: ...
    @sudo.setter
    def sudo(self, value: Mock) -> None: ...  # pyright: ignore[reportIncompatibleMethodOverride]
    def set_result_for(self, attname: str, command: str, result: Result) -> None: ...
