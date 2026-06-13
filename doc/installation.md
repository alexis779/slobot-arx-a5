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

From this repo root:

```bash
git clone https://github.com/ARXroboticsX/A5.git ../A5
cd ../A5 && ./build.sh
export SLOBOT_ARX_A5_ROOT=$(pwd)
```

## CAN interface

Find the USB port

```
% ls /dev/ttyACM*
/dev/ttyACM0  /dev/ttyACM1
```

```bash
sudo slcand -o -c -s8 /dev/ttyACM0 can0
sudo ip link set can0 up type can bitrate 1000000
```

Tear down:

```bash
sudo ip link set can0 down
sudo pkill -f "slcand.*can0"
```