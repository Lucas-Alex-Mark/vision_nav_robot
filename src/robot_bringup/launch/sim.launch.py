import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node


def generate_launch_description():
    desc_pkg = get_package_share_directory('robot_description')
    urdf = os.path.join(desc_pkg, 'urdf', 'robot.urdf.xacro')
    robot_description = {'robot_description': Command(['xacro ', urdf]),
                         'use_sim_time': True}

    world = os.path.join(
        get_package_share_directory('robot_bringup'),
        'worlds', 'warehouse.sdf')

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'),
            'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': '-r -s ' + world}.items())

    spawn = Node(
        package='ros_gz_sim', executable='create',
        arguments=['-name', 'vision_nav_robot',
                   '-topic', 'robot_description',
                   '-z', '0.05'],
        output='screen')

    bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        ],
        output='screen')

    return LaunchDescription([
        gz_sim,
        Node(package='robot_state_publisher',
             executable='robot_state_publisher',
             parameters=[robot_description]),
        spawn,
        bridge,
    ])
