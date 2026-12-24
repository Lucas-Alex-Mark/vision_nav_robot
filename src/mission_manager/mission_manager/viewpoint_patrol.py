import math
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


def make_pose(navigator, x, y, yaw_deg):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = x
    pose.pose.position.y = y
    yaw = math.radians(yaw_deg)
    pose.pose.orientation.z = math.sin(yaw / 2.0)
    pose.pose.orientation.w = math.cos(yaw / 2.0)
    return pose


def main():
    rclpy.init()
    navigator = BasicNavigator()
    navigator.waitUntilNav2Active(localizer='amcl')
    print('Nav2 active, starting patrol')

    viewpoints = [
        ('east_aisle', 3.0, 0.0, 0.0),
        ('west_aisle', -3.0, 0.0, 180.0),
        ('centre', 0.0, 0.0, 0.0),
    ]

    results = []
    for name, x, y, yaw in viewpoints:
        print(f'--- Going to {name} ({x}, {y}, yaw {yaw})')
        start = time.time()
        navigator.goToPose(make_pose(navigator, x, y, yaw))
        while not navigator.isTaskComplete():
            feedback = navigator.getFeedback()
            if feedback:
                print(f'  distance remaining: {feedback.distance_remaining:.2f} m')
            time.sleep(2.0)
        result = navigator.getResult()
        elapsed = time.time() - start
        print(f'--- {name}: {result} in {elapsed:.1f} s')
        results.append((name, str(result), round(elapsed, 1)))

    print('PATROL SUMMARY:', results)
    navigator.lifecycleShutdown()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
