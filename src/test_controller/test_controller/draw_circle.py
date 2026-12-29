#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
#import Twist message type
#Twist represent linear and angular velocity
from geometry_msgs.msg import Twist

class DrawCircleNode(Node):
    def __init__(self):
        #initialise ROS2 node with name draw_circle
        super().__init__("draw_circle")
        #create publisher given type, topic and buffer
        self.cmd_vel_pub = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        #timer ensures the node executes a function at a repeated interval
        self.timer = self.create_timer(0.5, self.send_velocity_commad)
        #prints the message in terminal
        self.get_logger().info("DrawCircleNode has started")

    def send_velocity_commad(self):
        msg = Twist()
        #make changes to Twist
        msg.linear.x = 2.0
        msg.angular.z = 1.0

        #send changes 
        self.cmd_vel_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = DrawCircleNode()
    rclpy.spin(node)
    rclpy.shutdown()
