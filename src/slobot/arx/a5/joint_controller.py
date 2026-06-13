"""Joint controller for the ARX A5 arm.

If the robot does not behave as expected (stiff joints, motor faults, or
unresponsive controls), power-cycle the arm by unplugging and replugging
its power supply before retrying.
"""

from __future__ import annotations

import argparse
import signal
import time
from typing import TYPE_CHECKING, Any, Sequence

from slobot.arx.a5.loader import setup_a5_environment
from slobot.arx.a5.step_handler import CsvStepHandler, NullStepHandler, StepHandler

if TYPE_CHECKING:
    from bimanual import SingleArm


class JointController:
    """Run a fixed-rate control loop with gravity compensation."""

    def __init__(
        self,
        arms: Sequence[SingleArm],
        control_period: float = 0.01,
        step_handler: StepHandler | None = None,
    ) -> None:
        """
        Args:
            arms: Arm instances to control each control cycle.
            control_period: Control loop period in seconds (default 10 ms).
            step_handler: Callback invoked once per control cycle.
        """
        self._arms = list(arms)
        self.control_period = control_period
        self._step_handler = step_handler or NullStepHandler()

    def enable_gravity_compensation(self) -> None:
        for arm in self._arms:
            arm.gravity_compensation()

    def go_home(self) -> None:
        for arm in self._arms:
            arm.go_home()
        time.sleep(0.5)

    def cleanup(self) -> None:
        self._step_handler.close()

    def step(self) -> None:
        """Called once per control cycle. Override for custom joint control."""
        self._step_handler.handle_step(self._arms)

    def run(self) -> None:
        signal.signal(signal.SIGINT, self._handle_sigint)

        self.enable_gravity_compensation()

        try:
            while True:
                loop_start = time.perf_counter()
                self.step()
                elapsed = time.perf_counter() - loop_start
                time.sleep(max(0.0, self.control_period - elapsed))
        finally:
            self.cleanup()

    def _handle_sigint(self, signum: int, frame: Any) -> None:
        self.cleanup()
        raise SystemExit(0)


def _arm_config(can_port: str, urdf_name: str, control_period: float) -> dict[str, object]:
    return {
        "can_port": can_port,
        "urdf_name": urdf_name,
        "dt": control_period,
    }


def main_single() -> None:
    parser = argparse.ArgumentParser(description="Run joint control on a single ARX A5 arm.")
    parser.add_argument("--can-port", default="can0", help="CAN interface name.")
    parser.add_argument(
        "--control-period",
        type=float,
        default=0.01,
        help="Control loop period in seconds (default: 0.01 = 10 ms).",
    )
    parser.add_argument(
        "--urdf-name",
        default="a5.urdf",
        help="URDF file name inside the A5 SDK bimanual/script/ directory.",
    )
    parser.add_argument(
        "--csv",
        default="joint_positions.csv",
        help="CSV file path for joint position recording.",
    )
    args = parser.parse_args()
    setup_a5_environment()
    from bimanual import SingleArm

    arm = SingleArm(_arm_config(args.can_port, args.urdf_name, args.control_period))
    JointController(
        arms=[arm],
        control_period=args.control_period,
        step_handler=CsvStepHandler(args.csv),
    ).run()


def main_dual() -> None:
    parser = argparse.ArgumentParser(description="Run joint control on two ARX A5 arms.")
    parser.add_argument("--left-can-port", default="can0", help="Left arm CAN interface.")
    parser.add_argument("--right-can-port", default="can1", help="Right arm CAN interface.")
    parser.add_argument(
        "--control-period",
        type=float,
        default=0.01,
        help="Control loop period in seconds (default: 0.01 = 10 ms).",
    )
    parser.add_argument(
        "--urdf-name",
        default="a5.urdf",
        help="URDF file name inside the A5 SDK bimanual/script/ directory.",
    )
    parser.add_argument(
        "--csv",
        default="joint_positions.csv",
        help="CSV file path for joint position recording.",
    )
    args = parser.parse_args()
    setup_a5_environment()
    from bimanual import SingleArm

    left_arm = SingleArm(_arm_config(args.left_can_port, args.urdf_name, args.control_period))
    right_arm = SingleArm(_arm_config(args.right_can_port, args.urdf_name, args.control_period))
    JointController(
        arms=[left_arm, right_arm],
        control_period=args.control_period,
        step_handler=CsvStepHandler(args.csv, arm_prefixes=["left", "right"]),
    ).run()


if __name__ == "__main__":
    main_single()
