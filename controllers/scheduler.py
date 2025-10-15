"""
CPU Scheduler implementation for traffic management.
Implements various scheduling algorithms: FCFS, Round Robin, Priority, and Dynamic.
"""

import time
from collections import deque
from entities.lane import Direction

class Scheduler:
    """CPU Scheduler for traffic intersection management."""
    
    def __init__(self, sync_manager):
        self.sync_manager = sync_manager
        
        # Available algorithms
        self.algorithms = {
            "FCFS": self._fcfs_schedule,
            "Round Robin": self._round_robin_schedule,
            "Priority": self._priority_schedule,
            "Dynamic": self._dynamic_schedule
        }
        
        self.current_algorithm = "FCFS"
        
        # Round Robin specific
        self.rr_time_slice = 3000  # milliseconds
        self.rr_current_time = 0
        self.rr_direction_index = 0
        self.rr_directions = ['north', 'south', 'east', 'west']
        
        # Dynamic scheduling
        self.dynamic_weights = {
            'north': 1.0,
            'south': 1.0,
            'east': 1.0,
            'west': 1.0
        }
        self.dynamic_base_time = 2000  # milliseconds
        self.dynamic_max_time = 5000  # milliseconds
        
        # Statistics
        self.total_vehicles_processed = 0
        self.total_waiting_time = 0
        self.algorithm_start_time = time.time()
        
        # Current state
        self.current_green_direction = None
        self.green_start_time = 0
        self.green_duration = 0
    
    def set_algorithm(self, algorithm_name):
        """Set the current scheduling algorithm."""
        if algorithm_name in self.algorithms:
            self.current_algorithm = algorithm_name
            self.algorithm_start_time = time.time()
            print(f"Switched to {algorithm_name} scheduling")
            
            # Reset algorithm-specific state
            if algorithm_name == "Round Robin":
                self.rr_current_time = 0
                self.rr_direction_index = 0
            elif algorithm_name == "Dynamic":
                self.dynamic_weights = {d: 1.0 for d in self.dynamic_weights}
    
    def get_current_algorithm(self):
        """Get the current scheduling algorithm."""
        return self.current_algorithm
    
    def update(self, dt, lanes):
        """Update the scheduler and manage traffic lights."""
        current_time = time.time() * 1000  # Convert to milliseconds
        
        # Check for deadlock
        self.sync_manager.check_for_deadlock(lanes)
        
        # Get scheduling decision
        green_direction = self.algorithms[self.current_algorithm](lanes, current_time)
        
        # Update traffic light state
        if green_direction != self.current_green_direction:
            self._change_traffic_light(green_direction, current_time)
        
        # Update statistics
        self._update_statistics(lanes)
    
    def _change_traffic_light(self, direction, current_time):
        """Change the traffic light to the specified direction."""
        if direction and direction != self.current_green_direction:
            # Release current intersection if locked
            if self.current_green_direction:
                self.sync_manager.release_intersection(self.current_green_direction)
            
            # Acquire intersection for new direction
            if self.sync_manager.acquire_intersection(direction):
                self.current_green_direction = direction
                self.green_start_time = current_time
                self.green_duration = self._calculate_green_duration(direction)
                print(f"Traffic light changed to {direction.upper()}")
            else:
                print(f"Failed to acquire intersection for {direction.upper()}")
    
    def _calculate_green_duration(self, direction):
        """Calculate green light duration based on algorithm."""
        if self.current_algorithm == "Round Robin":
            return self.rr_time_slice
        elif self.current_algorithm == "Dynamic":
            return min(
                self.dynamic_base_time * self.dynamic_weights.get(direction, 1.0),
                self.dynamic_max_time
            )
        else:
            return 3000  # Default 3 seconds
    
    def _fcfs_schedule(self, lanes, current_time):
        """First Come First Served scheduling."""
        # Find the direction with the oldest vehicle
        oldest_time = float('inf')
        oldest_direction = None
        
        for direction, lane in lanes.items():
            if lane.vehicles:
                # Get the first vehicle (FIFO)
                first_vehicle = lane.vehicles[0]
                if first_vehicle.get_total_waiting_time() < oldest_time:
                    oldest_time = first_vehicle.get_total_waiting_time()
                    oldest_direction = direction.value
        
        return oldest_direction
    
    def _round_robin_schedule(self, lanes, current_time):
        """Round Robin scheduling with time slices."""
        # Check if current time slice has expired
        if (self.current_green_direction and 
            current_time - self.green_start_time >= self.green_duration):
            
            # Move to next direction
            self.rr_direction_index = (self.rr_direction_index + 1) % len(self.rr_directions)
            self.rr_current_time = current_time
        
        # Get current direction
        current_direction = self.rr_directions[self.rr_direction_index]
        
        # Check if current direction has vehicles
        if lanes[Direction(current_direction)].vehicles:
            return current_direction
        
        # If current direction is empty, find next direction with vehicles
        for i in range(len(self.rr_directions)):
            direction = self.rr_directions[(self.rr_direction_index + i) % len(self.rr_directions)]
            if lanes[Direction(direction)].vehicles:
                self.rr_direction_index = (self.rr_direction_index + i) % len(self.rr_directions)
                return direction
        
        return None
    
    def _priority_schedule(self, lanes, current_time):
        """Priority scheduling based on vehicle types."""
        highest_priority = -1
        priority_direction = None
        
        for direction, lane in lanes.items():
            if lane.vehicles:
                # Get highest priority vehicle in this lane
                highest_vehicle = lane.get_vehicle_by_priority()
                if highest_vehicle and highest_vehicle.get_priority() > highest_priority:
                    highest_priority = highest_vehicle.get_priority()
                    priority_direction = direction.value
        
        return priority_direction
    
    def _dynamic_schedule(self, lanes, current_time):
        """Dynamic scheduling based on queue lengths and waiting times."""
        # Calculate weights based on queue length and waiting time
        for direction, lane in lanes.items():
            queue_length = len(lane.vehicles)
            avg_waiting_time = lane.average_waiting_time
            
            # Weight = queue_length * (1 + waiting_time_factor)
            waiting_factor = min(avg_waiting_time / 1000, 2.0)  # Cap at 2x
            self.dynamic_weights[direction.value] = queue_length * (1 + waiting_factor)
        
        # Find direction with highest weight
        max_weight = 0
        selected_direction = None
        
        for direction, weight in self.dynamic_weights.items():
            if weight > max_weight and lanes[Direction(direction)].vehicles:
                max_weight = weight
                selected_direction = direction
        
        return selected_direction
    
    def _update_statistics(self, lanes):
        """Update scheduler statistics."""
        # Count total vehicles
        total_vehicles = sum(len(lane.vehicles) for lane in lanes.values())
        
        # Calculate total waiting time
        total_waiting = sum(
            sum(vehicle.get_waiting_time() for vehicle in lane.vehicles)
            for lane in lanes.values()
        )
        
        self.total_vehicles_processed = total_vehicles
        self.total_waiting_time = total_waiting
    
    def get_congestion_level(self):
        """Get overall congestion level."""
        if self.total_vehicles_processed < 5:
            return "Low"
        elif self.total_vehicles_processed < 15:
            return "Medium"
        else:
            return "High"
    
    def get_statistics(self):
        """Get scheduler statistics."""
        return {
            'algorithm': self.current_algorithm,
            'total_vehicles': self.total_vehicles_processed,
            'total_waiting_time': self.total_waiting_time,
            'current_green_direction': self.current_green_direction,
            'congestion_level': self.get_congestion_level()
        }
