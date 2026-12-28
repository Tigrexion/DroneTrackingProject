# ArduPilot, ROS 2 & Gazebo Setup Guide

This guide documents the installation and configuration of **ROS 2 Jazzy**, **Gazebo Harmonic**, and **ArduPilot SITL** in an Ubuntu 24.04 virtual machine using VirtualBox.

## Prerequisites

- Oracle VirtualBox
- Ubuntu 24.04 ISO
- ROS 2 Jazzy
- Gazebo Harmonic
- ArduPilot
- MAVProxy

---

## 1. Install Ubuntu 24.04

1. Download the Ubuntu 24.04 ISO file.
2. Create a new virtual machine using VirtualBox.
3. Allocate sufficient RAM, CPU cores and storage to the VM.
4. Install Ubuntu and complete the initial setup.

## 2. Install ROS 2 Jazzy

Follow the official ROS 2 installation guide:

[ROS 2 Jazzy – Ubuntu Install (Debian Packages)](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)

## 3. Configure the ROS 2 Environment

Source the ROS 2 setup script to configure the environment.

```bash
# Source ROS 2 Jazzy
source /opt/ros/jazzy/setup.bash

# Automatically source ROS 2 whenever a new terminal is opened
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
```

> **Note:** Replace `setup.bash` with `setup.sh` or `setup.zsh` if using a different shell.

## 4. Test the ROS 2 Installation

Run the publisher and subscriber examples to verify that ROS 2 is working correctly.

**Terminal 1 – C++ Talker**

```bash
source /opt/ros/jazzy/setup.bash
ros2 run demo_nodes_cpp talker
```

**Terminal 2 – Python Listener**

Open a new terminal and run:

```bash
source /opt/ros/jazzy/setup.bash
ros2 run demo_nodes_py listener
```

The talker should continuously publish messages, while the listener receives and displays them.

This verifies that both the C++ and Python ROS 2 APIs are functioning correctly.

## 5. Set Up the ArduPilot ROS 2 Workspace

### 5.1 Create the Workspace and Clone Repositories

```bash
mkdir -p ~/ardu_ws/src
cd ~/ardu_ws/src

# Download the repository configuration
wget https://raw.githubusercontent.com/ArduPilot/ardupilot/master/Tools/ros2/ros2.jazzy.repos

# Import repositories
vcs import --recursive < ros2.jazzy.repos
```

### 5.2 Install Dependencies

```bash
cd ~/ardu_ws

source /opt/ros/jazzy/setup.bash

sudo apt update
rosdep update

rosdep install --rosdistro ${ROS_DISTRO} \
    --from-paths src \
    --ignore-src \
    --skip-keys microxrcedds_agent
```

### 5.3 Install Micro XRCE-DDS Generator

Micro XRCE-DDS-Gen requires Java to build.

**Install Java**

```bash
sudo apt install default-jre
sudo apt install openjdk-17-jre
sudo apt install openjdk-17-jdk
```

**Switch to Java 17**

```bash
# Select Java 17
sudo update-alternatives --config java

# Select Java 17 compiler
sudo update-alternatives --config javac
```

**Clone and Build Micro XRCE-DDS-Gen**

```bash
cd ~/ardu_ws

git clone --recurse-submodules \
    https://github.com/ardupilot/Micro-XRCE-DDS-Gen.git

cd Micro-XRCE-DDS-Gen

./gradlew assemble

# Add the generator scripts to PATH
echo "export PATH=\$PATH:$PWD/scripts" >> ~/.bashrc
```

**Switch Back to Java 21**

After building, restore Java 21 as the default version.

```bash
# Select Java 21
sudo update-alternatives --config java

# Select Java 21 compiler
sudo update-alternatives --config javac
```

**Verify Installation**

```bash
source ~/.bashrc

microxrceddsgen -help
```

### 5.4 Build the Workspace

```bash
cd ~/ardu_ws

source /opt/ros/jazzy/setup.bash

colcon build --cmake-args -DBUILD_TESTING=ON
```

## 6. Install and Launch ArduPilot SITL

### 6.1 Install pipx

Install pipx to manage Python applications in isolated environments.

```bash
sudo apt install pipx
```

Ensure that pipx's installation directory is added to PATH.

```bash
pipx ensurepath
```

### 6.2 Install MAVProxy

```bash
pipx install MAVProxy
```

### 6.3 Launch ArduPilot SITL

```bash
source /opt/ros/jazzy/setup.bash

cd ~/ardu_ws

# Build the ArduPilot SITL package
colcon build --packages-up-to ardupilot_sitl

# Source the workspace
source install/setup.bash

# Launch SITL using UDP
ros2 launch ardupilot_sitl sitl_dds_udp.launch.py transport:=udp4
```

## 7. Install Gazebo Harmonic

Follow the official Gazebo installation instructions:

[Gazebo Documentation – Installation](https://gazebosim.org/docs/harmonic/install/)

Ensure that Gazebo Harmonic is installed and functioning before proceeding.

### 7.1 VirtualBox Rendering Issue

When running Gazebo inside VirtualBox with 3D acceleration enabled, the simulation window may display a black screen instead of rendering the 3D scene.

This is caused by compatibility issues with the OpenGL renderer.

**Solution: Use Ogre instead of Ogre2.**

```bash
gz sim -v 4 shapes.sdf --render-engine ogre
```

The `-v 4` argument sets the logging verbosity level.

| Level | Description |
|---|---|
| `-v 0` | No/minimal logging |
| `-v 1` | Errors |
| `-v 2` | Warnings |
| `-v 3` | Informational messages |
| `-v 4` | Debug messages |

## 8. Integrate Gazebo with ArduPilot

### 8.1 Clone Required Repositories

```bash
cd ~/ardu_ws

vcs import --input \
    https://raw.githubusercontent.com/ArduPilot/ardupilot_gz/main/ros2_gz.repos \
    --recursive src
```

### 8.2 Switch Repositories to Jazzy

The repositories must use the Jazzy-compatible branches.

```bash
git -C src/micro_ros_agent checkout jazzy
git -C src/ros_gz checkout jazzy
git -C src/sdformat_urdf checkout jazzy
```

Verify the branches:

```bash
git -C src/micro_ros_agent branch --show-current
git -C src/ros_gz branch --show-current
git -C src/sdformat_urdf branch --show-current
```

### 8.3 Configure Gazebo Version

Open `.bashrc`:

```bash
nano ~/.bashrc
```

Add the following line at the bottom:

```bash
export GZ_VERSION=harmonic
```

### 8.4 Install Dependencies

```bash
cd ~/ardu_ws

source /opt/ros/jazzy/setup.bash

sudo apt update
rosdep update

rosdep install --from-paths src --ignore-src -r
```

## 9. Build and Test the Gazebo Integration

Virtual machines may run out of memory when compiling multiple C++ files simultaneously.

To prevent this, limit compilation to a single process using `MAKEFLAGS="-j1"` and `--parallel-workers 1`.

```bash
cd ~/ardu_ws

MAKEFLAGS="-j1" colcon build \
    --packages-up-to ardupilot_gz_bringup \
    --parallel-workers 1
```

## 10. Launch Gazebo with ArduPilot

### 10.1 Source the Workspace

```bash
cd ~/ardu_ws

source install/setup.bash
```

### 10.2 Launch the Simulation

```bash
ros2 launch ardupilot_gz_bringup iris_runway.launch.py transport:=udp4
```

### 10.3 Fix Missing Drone Models

If the drone model fails to load, Gazebo may not be able to locate the required model and resource files.

Open `.bashrc`:

```bash
nano ~/.bashrc
```

Add the following lines:

```bash
export GZ_SIM_RESOURCE_PATH=$GZ_SIM_RESOURCE_PATH:$HOME/ardu_ws/install/ardupilot_gazebo/share

export SDF_PATH=$GZ_SIM_RESOURCE_PATH
```

Verify the environment variables:

```bash
echo $GZ_SIM_RESOURCE_PATH
echo $SDF_PATH
```

Reload the environment:

```bash
source ~/.bashrc
```

## 11. Connect MAVProxy

Open a separate terminal and launch MAVProxy to communicate with the simulated drone.

```bash
mavproxy.py --console --map --aircraft test --master=:14550
```

This opens the MAVProxy console and map, allowing you to send commands to the SITL vehicle.

## 12. Test and Control the Drone

Enter the following commands in the MAVProxy terminal.

**Switch to GUIDED mode**

```bash
mode GUIDED
```

**Arm the drone**

```bash
arm throttle
```

**Take off to 5 metres**

```bash
takeoff 5
```

**Land the drone**

```bash
mode LAND
```

If everything is configured correctly, the simulated drone should arm, take off and land successfully.

---

## References

- [ROS 2 Jazzy Installation](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)
- [Gazebo Harmonic Documentation](https://gazebosim.org/docs/harmonic/)
- [ArduPilot Documentation](https://ardupilot.org/dev/)
- [ArduPilot ROS 2 Integration](https://github.com/ArduPilot/ardupilot)
- [ArduPilot Gazebo Integration](https://github.com/ArduPilot/ardupilot_gz)
- [Micro XRCE-DDS-Gen](https://github.com/ardupilot/Micro-XRCE-DDS-Gen)

---

**End of Setup Guide**
