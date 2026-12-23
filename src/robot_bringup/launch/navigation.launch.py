import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    bringup = get_package_share_directory('robot_bringup')
    nav2 = get_package_share_directory('nav2_bringup')
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(bringup, 'launch', 'sim.launch.py')))
    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2, 'launch', 'localization_launch.py')),
        launch_arguments={
            'map': os.path.join(bringup, 'maps', 'warehouse.yaml'),
            'use_sim_time': 'true',
            'autostart': 'true',
            'params_file': os.path.join(bringup, 'config', 'nav2_params.yaml'),
        }.items())
    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2, 'launch', 'navigation_launch.py')),
        launch_arguments={
            'use_sim_time': 'true',
            'autostart': 'true',
            'params_file': os.path.join(bringup, 'config', 'nav2_params.yaml'),
        }.items())
    rviz = Node(
        package='rviz2', executable='rviz2', name='rviz2', output='screen',
        arguments=['-d', os.path.join(nav2, 'rviz', 'nav2_default_view.rviz')],
        parameters=[{'use_sim_time': True}])
    return LaunchDescription([sim, localization, navigation, rviz])
