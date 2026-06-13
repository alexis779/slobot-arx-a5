# Installation

## Python venv

```bash
python3.13 -m venv .venv
. .venv/bin/activate
```

## Dependencies

### 1. slobot-arx-a5

```bash
uv pip install -e .
```

### 2. ARX A5 SDK

The SDK URDF `bimanual/script/a5.urdf` uses ROS `package://` mesh paths. For Genesis, use `bimanual/script/a5_genesis.urdf` (relative `../../meshes/` paths). From this repo root:

```bash
git clone https://github.com/ARXroboticsX/A5.git ../A5
cd ../A5 && ./build.sh
export SLOBOT_ARX_A5_ROOT=$(pwd)
```
