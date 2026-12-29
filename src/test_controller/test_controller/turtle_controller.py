#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

from turtlesim.msg import Pose
from geometry_msgs.msg import Twist
from turtlesim.srv import SetPen
from functools import partial

class TurtleControllerNode(Node):
    def __init__(self):
        super().__init__("turtle_controller")

        #previous_x is used to check if turtle is already on left/right side
        self.previous_x = 0

        #create publisher given type, topic and buffer
        self.cmd_vel_pub = self.create_publisher(
            Twist, "/turtle1/cmd_vel", 10)

        #create subscriber using type, topic, callback and queue size/buffer
        self.pose_subscriber = self.create_subscription(
            Pose, "/turtle1/pose", self.pose_callback, 10)

        self.get_logger().info("Turtle controller has been started")

    #responsible for the callback which is what happens when a message is recieved
    #passes Pose message into it
    def pose_callback(self, pose: Pose):
        #create new Twist message
        cmd = Twist()

        #check if turtle is near edge
        if pose.x > 9.0 or pose.x < 2.0 or pose.y > 9.0 or pose.y < 2.0:
            #if so, then turn turtle around
            cmd.linear.x = 1.0
            cmd.angular.z = 0.9

        #otherwise move forward
        else:
            cmd.linear.x = 5.0
            cmd.angular.z = 0.0

        #publish to send the new values to turtlesim
        self.cmd_vel_pub.publish(cmd)

        #check if turtle is already on left/right side
        #this decreases the amount the service is called
        if pose.x > 5.5 and self.previous_x <= 5.5:
            self.previous_x = pose.x
            self.get_logger().info("Set colour to red")
            self.call_set_pen_service(255, 0, 0, 3, 0)

        elif pose.x <= 5.5 and self.previous_x > 5.5:
            self.previous_x = pose.x
            self.get_logger().info("Set colour to green")
            self.call_set_pen_service(0, 255, 0, 3, 0)

    #this service changes line colour depending on coordinates
    def call_set_pen_service(self, r, g, b, width, off):
        #create ROS2 service client using topic and type
        client = self.create_client(SetPen, "/turtle1/set_pen")

        #wait for up to one second before printing Waiting for service
        while not client.wait_for_service(1.0):
            self.get_logger().warn("Waiting for service...")

        #create request object for the SetPen service
        request = SetPen.Request()

        #assign values to each attributes
        request.r = r
        request.g = g
        request.b = b
        request.width = width
        request.off = off

        #async sends the request without forcing the program to wait
        #result is the result of an operation that hasnt finished yet
        future = client.call_async(request)

        #this means that once the service request is finished
        #do callback_set_pen()
        future.add_done_callback(partial(self.callback_set_pen))

    #runs after service request finished
    def callback_set_pen(self, future):
        try:
            #check if the future response has no errors
            response = future.result()

        #if there is anm error, catch and print it
        except Exception as e:
            self.get_logger().error("Service call failed: %r" % (e,))

def main(args=None):
    rclpy.init(args=args)

    node = TurtleControllerNode()
    rclpy.spin(node)

    rclpy.shutdown()