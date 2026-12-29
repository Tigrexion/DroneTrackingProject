from setuptools import find_packages, setup

package_name = 'test_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='vboxuser',
    maintainer_email='vboxuser@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            #ROS2 executable = package.file:function
            "test_node = test_controller.first_node:main",
            #ROS2 executable that runs Draw Circle
            "draw_circle = test_controller.draw_circle:main",
            "pose_subscriber = test_controller.pose_subscriber:main",
            "turtle_controller = test_controller.turtle_controller:main"
        ],
    },
)
