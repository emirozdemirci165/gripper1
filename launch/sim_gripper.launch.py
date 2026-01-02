import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_path = get_package_share_directory('my_gripper_pkg')
    xacro_file = os.path.join(pkg_path, 'urdf', 'gripper.urdf.xacro')

    # Xacro'yu işle
    doc = xacro.process_file(xacro_file)
    robot_desc = doc.toxml()

    # 1. Robot State Publisher
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_desc}]
    )

    # 2. YENİ GAZEBO'yu Başlat (Empty World)
    # Jazzy'de "gazebo_ros" yerine "ros_gz_sim" kullanılır
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': '-r empty.sdf'}.items(),
    )

    # 3. Robotu Yarat (Spawn)
    create_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description',
                   '-name', 'my_gripper',
                   '-z', '0.5'], # Yerden 0.5m yukarida baslasin
        output='screen',
    )

    # 4. Kontrolcüleri Yükle
    load_jsb = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster"],
        output="screen",
    )

    load_gripper_ctrl = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["gripper_controller"],
        output="screen",
    )

    return LaunchDescription([
        node_robot_state_publisher,
        gz_sim,
        create_entity,
        load_jsb,
        load_gripper_ctrl
    ])