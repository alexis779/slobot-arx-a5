"""Step handlers invoked once per control cycle."""

from __future__ import annotations

import csv
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING, Sequence

if TYPE_CHECKING:
    from bimanual import SingleArm


class StepHandler(ABC):
    """Handle one control-cycle callback with access to the arms."""

    @abstractmethod
    def handle_step(self, arms: Sequence[SingleArm]) -> None:
        """Called once per control cycle with the active arm instances."""

    def close(self) -> None:
        pass


class NullStepHandler(StepHandler):
    def handle_step(self, arms: Sequence[SingleArm]) -> None:
        pass


class CsvStepHandler(StepHandler):
    """Record joint positions to a CSV file on each control cycle."""

    def __init__(
        self,
        csv_path: str | Path,
        arm_prefixes: Sequence[str] | None = None,
        num_joints: int = 7,
    ) -> None:
        self._num_joints = num_joints
        self._arm_prefixes = list(arm_prefixes or [])
        self._csv_path = Path(csv_path)
        self._file = self._csv_path.open("w", newline="")
        self._writer = csv.writer(self._file)
        self._start_time = time.perf_counter()
        header = ["elapsed_time", *self._joint_columns()]
        self._writer.writerow(header)

    def _joint_columns(self) -> list[str]:
        if not self._arm_prefixes:
            return [f"joint_{i}" for i in range(self._num_joints)]
        columns: list[str] = []
        for prefix in self._arm_prefixes:
            columns.extend(f"{prefix}_joint_{i}" for i in range(self._num_joints))
        return columns

    def handle_step(self, arms: Sequence[SingleArm]) -> None:
        elapsed_time = time.perf_counter() - self._start_time
        positions: list[float] = []
        for arm in arms:
            positions.extend(arm.get_joint_positions())
        self._writer.writerow([elapsed_time, *positions])

    def close(self) -> None:
        self._file.close()
