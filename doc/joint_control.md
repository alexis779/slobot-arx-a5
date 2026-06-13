# Joint control

Run a fixed-rate control loop on the ARX A5 arm with gravity compensation enabled. The arm should feel backdrivable.

## Single arm

```bash
SLOBOT_ARX_A5_ROOT=../A5 uv run slobot-single-arm-joint-control --can-port can0 --control-period 0.01 --csv joint_positions.csv 2>&1 | grep -v "ARX方舟无限"
```

## Dual arm

```bash
SLOBOT_ARX_A5_ROOT=../A5 uv run slobot-dual-arm-joint-control --left-can-port can0 --right-can-port can1 --control-period 0.01 --csv joint_positions.csv 2>&1 | grep -v "ARX方舟无限"
```

Dual-arm CSV columns use `left_joint_*` and `right_joint_*` prefixes. Gravity compensation is enabled once before the control loop starts.