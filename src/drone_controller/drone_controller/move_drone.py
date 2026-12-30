#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

from geometry_msgs.msg import TwistStamped
from functools import partial

#drone topics and services
from mavros_msgs.srv import CommandTOL
from mavros_msgs.srv import CommandBool
from mavros_msgs.srv import SetMode
from mavros_msgs.msg import State

class MoveDrone(Node):
    def __init__(self):
        super().__init__("move_drone")
        self.arm_motors_service_pending = False
        self.flight_mode_service_pending = False
        self.takeoff_service_pending = False

        self.mode = "STABILIZE"
        self.armed = False
        self.takeoff = False

        #create ROS2 services client using topic and type
        self.arm_client = self.create_client(CommandBool, "/mavros/cmd/arming")
        self.flight_mode_client = self.create_client(SetMode, "/mavros/set_mode")
        # self.flight_mode_client = self.create_client(ModeSwitch, "/ap/v1/mode_switch")
        self.takeoff_client = self.create_client(CommandTOL, "/mavros/cmd/takeoff")

        #create publisher given type, topic and buffer
        self.cmd_vel_pub = self.create_publisher(TwistStamped, "/ap/v1/cmd_vel", 10)

        #create subscriber
        #why did the topic change from /mavros/state to /state?
        self.state_subscriber = self.create_subscription(State, "/mavros/state", self.state_callback, 10)
        # self.state_subscriber = self.create_subscription(Status, "/ap/v1/status", self.state_callback, 10)

        #timer ensures the node executes a function at a repeated interval
        self.timer = self.create_timer(0.2, self.takeoff_commad)
        #prints the message in terminal

        self.get_logger().info("MoveDrone has started")

    #uses State to check if drone armed
    def takeoff_commad(self):
        # print(self.armed, self.mode, self.flight_mode_service_pending)

        if self.mode != "GUIDED":
            if self.flight_mode_service_pending == False:
                #change drone flight mode
                self.call_flight_mode_service("GUIDED")


        #check if any service requests pending
        elif self.armed == False:
            if self.arm_motors_service_pending == False:
                #arm drone if not already armed
                self.call_arm_motors_service(True)

        # print(self.armed, self.mode, self.takeoff_service_pending)

        elif self.takeoff == False:
            if self.takeoff_service_pending == False:
                self.call_takeoff_service(2.0)

        #stop repeating once drone takes off
        if self.takeoff == True:
            self.timer.cancel()


            # else:
            #     msg = TwistStamped()
            #     #make changes to topic type TwistStamped 

            #     msg.header.stamp = self.get_clock().now().to_msg()
            #     msg.header.frame_id = "base_link"

            #     # msg.twist.linear.x = 0
            #     # msg.twist.linear.y = 0
            #     msg.twist.linear.z = 1.0

            #     # msg.twist.angular.x = 0
            #     # msg.twist.angular.y = 0
            #     # msg.twist.angular.z = 0

            #     #send changes 
            #     self.cmd_vel_pub.publish(msg)


    # def send_velocity_commad(self):
    #     if self.armed == True and self.mode == "GUIDED":
    #         if self.takeoff == False and self.takeoff_service_pending == False:
    #             self.call_takeoff_service(2.0)

    #         # else:
    #         #     msg = TwistStamped()
    #         #     #make changes to topic type TwistStamped 

    #         #     msg.header.stamp = self.get_clock().now().to_msg()
    #         #     msg.header.frame_id = "base_link"

    #         #     # msg.twist.linear.x = 0
    #         #     # msg.twist.linear.y = 0
    #         #     msg.twist.linear.z = 1.0

    #         #     # msg.twist.angular.x = 0
    #         #     # msg.twist.angular.y = 0
    #         #     # msg.twist.angular.z = 0

    #         #     #send changes 
    #         #     self.cmd_vel_pub.publish(msg)

    #     else:
    #         #check if any service requests pending
    #         if (self.arm_motors_service_pending == False and self.armed == False and self.takeoff == False):
    #             #arm drone if not already armed
    #             self.call_arm_motors_service(True)

    #         if (self.flight_mode_service_pending == False and self.mode != "GUIDED" and self.takeoff == False):
    #             #change drone flight mode
    #             self.call_flight_mode_service("GUIDED")

    #use arm motors service to arm motors
    def call_arm_motors_service(self, arm):
        #helps stop more requests while one is pending
        self.arm_motors_service_pending = True

        #wait for up to one second before printing Waiting for service
        while not self.arm_client.wait_for_service(1.0):
            self.get_logger().warn("Waiting for arm_motors_service...")

        #create request object for the SetPen service
        request = CommandBool.Request()

        #assign values to each attributes
        request.value = arm

        #async sends the request without forcing the program to wait
        #result is the result of an operation that hasnt finished yet
        future = self.arm_client.call_async(request)

        #this means that once the service request is finished
        #do callback_set_pen()
        future.add_done_callback(partial(self.callback_check, "arm_motors_service"))


    #use service to change flight modes
    def call_flight_mode_service(self, custom_mode):
        self.flight_mode_service_pending = True

        #wait for up to one second before printing Waiting for service
        while not self.flight_mode_client.wait_for_service(1.0):
            self.get_logger().warn("Waiting for flight_mode_service...")

        #create request object for the SetPen service
        request = SetMode.Request()

        #assign values to each attributes
        request.custom_mode = custom_mode

        #async sends the request without forcing the program to wait
        #result is the result of an operation that hasnt finished yet
        future = self.flight_mode_client.call_async(request)

        #this means that once the service request is finished
        future.add_done_callback(partial(self.callback_check, "flight_mode_service"))

    #takeoff once armed and in guided mode
    def call_takeoff_service(self, altitude):
        #helps stop more requests while one is pending
        self.takeoff_service_pending = True

        #wait for up to one second before printing Waiting for service
        while not self.takeoff_client.wait_for_service(1.0):
            self.get_logger().warn("Waiting for takeoff_service...")

        #create request object for the SetPen service
        request = CommandTOL.Request()

        #assign values to each attributes
        request.altitude = altitude

        #async sends the request without forcing the program to wait
        #result is the result of an operation that hasnt finished yet
        future = self.takeoff_client.call_async(request)

        #this means that once the service request is finished
        #do callback_set_pen()
        future.add_done_callback(partial(self.callback_check,"takeoff_service"))

    # def call_service(self, attribute, service):
    #     #helps stop more requests while one is pending
    #     self.service_pending = True

    #     #wait for up to one second before printing Waiting for service
    #     while not self.service_client.wait_for_service(1.0):
    #         self.get_logger().warn("Waiting for {}...".format(service))

    #     #create request object for the SetPen service
    #     request = CommandTOL.Request()

    #     #assign values to each attributes
    #     request.altitude = altitude

    #     #async sends the request without forcing the program to wait
    #     #result is the result of an operation that hasnt finished yet
    #     future = self.takeoff_client.call_async(request)

    #     #this means that once the service request is finished
    #     #do callback_set_pen()
    #     future.add_done_callback(partial(self.callback_check,"takeoff_service"))

    #     self.takeoff = True


    #runs after service request finished
    #this checks if the request was done, not if it was done correctly
    def callback_check(self, service, future):
        try:
            #check if the future response has no errors
            response = future.result()

            self.get_logger().info(f"{service} response: {response}")

        #if there is an error, catch and print it
        except Exception as e:
            self.get_logger().error("Service call failed: %r" % (e,))

        #turn off pending flags for the request
        if service == "arm_motors_service":
            self.arm_motors_service_pending = False

        elif service == "takeoff_service":
            self.takeoff_service_pending = False

            if response is not None:
                self.takeoff = response.success

        elif service == "flight_mode_service":
            self.flight_mode_service_pending = False

        #note how only takeoff requires a response as the other services are check with state_callback()


    #check state
    def state_callback(self, msg: State):
        prev_mode = self.mode
        self.mode = msg.mode

        # print(prev_mode, self.mode)

        if prev_mode != self.mode:
            self.get_logger().info("Drone mode changed to {} from {}!".format(self.mode, prev_mode))

        prev_armed = self.armed
        self.armed = msg.armed

        if prev_armed != self.armed:
            if self.armed == True:
                self.get_logger().info("Drone has been armed!")

            else:
                self.get_logger().info("Drone has been disarmed!")

        # prev_takeoff = self.takeoff
        # self.takeoff = msg.armed


def main(args=None):
    rclpy.init(args=args)

    node = MoveDrone()
    rclpy.spin(node)
    
    rclpy.shutdown()
