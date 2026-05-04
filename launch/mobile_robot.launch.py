#!/usr/bin/env python3
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    urdf_file  = PathJoinSubstitution([FindPackageShare('mobile_robot_description'), 'urdf', 'mobile_robot.urdf.xacro'])
    world_file = PathJoinSubstitution([FindPackageShare('mobile_robot_gazebo'), 'worlds', 'warehouse.sdf'])
    robot_description = ParameterValue(Command([FindExecutable(name='xacro'), ' ', urdf_file]), value_type=str)
    return LaunchDescription([
        ExecuteProcess(cmd=['gz', 'sim', '-r', world_file], output='screen'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot_description, 'use_sim_time': True}], output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='gz_ros_bridge',
             arguments=[
                 '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                 '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                 '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                 '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
             ], output='screen'),
        TimerAction(period=3.0, actions=[
            Node(package='ros_gz_sim', executable='create',
                 arguments=['-name','mobile_robot','-topic','robot_description','-x','0','-y','0','-z','0.15'],
                 output='screen')]),
        TimerAction(period=7.0, actions=[
            Node(package='controller_manager', executable='spawner', arguments=['joint_state_broadcaster'], output='screen')]),
        TimerAction(period=9.0, actions=[
            Node(package='controller_manager', executable='spawner', arguments=['arm_controller'], output='screen')]),
        TimerAction(period=11.0, actions=[
            Node(package='controller_manager', executable='spawner', arguments=['gripper_controller'], output='screen')]),
    ])
