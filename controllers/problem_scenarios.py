"""
Problem scenario system for demonstrating OS concepts.
Implements deadlock, starvation, priority inversion, and thrashing scenarios.
"""

import random
import time
from entities.vehicle import VehicleType
from entities.lane import Direction

class ProblemScenario:
    """Base class for problem scenarios."""
    
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.active = False
        self.start_time = 0
    
    def activate(self):
        """Activate the problem scenario."""
        self.active = True
        self.start_time = time.time()
        print(f"Problem scenario '{self.name}' activated")
    
    def deactivate(self):
        """Deactivate the problem scenario."""
        self.active = False
        print(f"Problem scenario '{self.name}' deactivated")
    
    def is_active(self):
        """Check if scenario is active."""
        return self.active
    
    def update(self, simulation):
        """Update the scenario (override in subclasses)."""
        pass

class DeadlockScenario(ProblemScenario):
    """Demonstrates deadlock by creating circular wait conditions."""
    
    def __init__(self):
        super().__init__("Deadlock", "All processes waiting for each other")
        self.deadlock_triggered = False
        self.trigger_time = 0
    
    def activate(self):
        super().activate()
        self.deadlock_triggered = False
        self.trigger_time = time.time() + 5  # Trigger after 5 seconds
    
    def update(self, simulation):
        if not self.active:
            return
        
        current_time = time.time()
        
        # Trigger deadlock after delay
        if not self.deadlock_triggered and current_time >= self.trigger_time:
            self._trigger_deadlock(simulation)
            self.deadlock_triggered = True
        
        # Auto-resolve after 10 seconds
        if self.deadlock_triggered and current_time >= self.trigger_time + 10:
            self._resolve_deadlock(simulation)
            self.deactivate()
    
    def _trigger_deadlock(self, simulation):
        """Trigger a deadlock scenario."""
        print("🔒 DEADLOCK SCENARIO: Creating circular wait condition...")
        
        # Force all lanes to have vehicles
        for direction, lane in simulation.lanes.items():
            if not lane.vehicles:
                # Spawn vehicles in all lanes
                simulation.spawn_vehicle()
        
        # Lock intersection in a way that creates deadlock
        simulation.sync_manager.intersection_locked = True
        simulation.sync_manager.locked_by = "deadlock_scenario"
        
        # Set all traffic lights to red
        for direction in Direction:
            simulation.traffic_light.light_states[direction] = 'red'
    
    def _resolve_deadlock(self, simulation):
        """Resolve the deadlock."""
        print("🔓 DEADLOCK RESOLVED: Releasing intersection...")
        simulation.sync_manager.intersection_locked = False
        simulation.sync_manager.locked_by = None

class StarvationScenario(ProblemScenario):
    """Demonstrates starvation by preventing some processes from getting resources."""
    
    def __init__(self):
        super().__init__("Starvation", "Some processes never get served")
        self.starved_directions = []
        self.priority_direction = None
    
    def activate(self):
        super().activate()
        # Choose one direction to be starved
        self.starved_directions = [Direction.WEST, Direction.SOUTH]
        self.priority_direction = Direction.NORTH
        print(f"🍽️ STARVATION SCENARIO: {[d.value for d in self.starved_directions]} will be starved")
    
    def update(self, simulation):
        if not self.active:
            return
        
        # Force priority direction to always get green light
        if simulation.traffic_light.light_states[self.priority_direction] != 'green':
            # Set priority direction to green
            for direction in Direction:
                simulation.traffic_light.light_states[direction] = 'red'
            simulation.traffic_light.light_states[self.priority_direction] = 'green'
            
            # Ensure intersection is available for priority direction
            if not simulation.sync_manager.intersection_locked:
                simulation.sync_manager.acquire_intersection(self.priority_direction.value)
        
        # Spawn vehicles in starved directions to show the problem
        if random.random() < 0.3:  # 30% chance each frame
            for direction in self.starved_directions:
                if len(simulation.lanes[direction].vehicles) < 3:
                    simulation.spawn_vehicle()

class PriorityInversionScenario(ProblemScenario):
    """Demonstrates priority inversion where low priority blocks high priority."""
    
    def __init__(self):
        super().__init__("Priority Inversion", "Low priority blocks high priority")
        self.low_priority_vehicle = None
        self.high_priority_vehicle = None
    
    def activate(self):
        super().activate()
        print("🔄 PRIORITY INVERSION: Low priority vehicle will block high priority")
    
    def update(self, simulation):
        if not self.active:
            return
        
        # Find vehicles of different priorities
        low_priority_vehicles = []
        high_priority_vehicles = []
        
        for lane in simulation.lanes.values():
            for vehicle in lane.vehicles:
                if vehicle.vehicle_type == VehicleType.BIKE:  # Low priority
                    low_priority_vehicles.append(vehicle)
                elif vehicle.vehicle_type == VehicleType.AMBULANCE:  # High priority
                    high_priority_vehicles.append(vehicle)
        
        # If we have both types, demonstrate the problem
        if low_priority_vehicles and high_priority_vehicles:
            # Make low priority vehicle block intersection
            if not simulation.sync_manager.intersection_locked:
                # Find a low priority vehicle and give it intersection access
                blocking_vehicle = low_priority_vehicles[0]
                simulation.sync_manager.acquire_intersection(blocking_vehicle.direction.value)
                
                # Set traffic light to red for high priority direction
                for vehicle in high_priority_vehicles:
                    simulation.traffic_light.light_states[vehicle.direction] = 'red'

class ThrashingScenario(ProblemScenario):
    """Demonstrates thrashing with excessive context switching."""
    
    def __init__(self):
        super().__init__("Thrashing", "Too many context switches")
        self.switch_timer = 0
        self.switch_interval = 500  # milliseconds
        self.switch_count = 0
    
    def activate(self):
        super().activate()
        self.switch_timer = 0
        self.switch_count = 0
        print("⚡ THRASHING SCENARIO: Rapid algorithm switching...")
    
    def update(self, simulation):
        if not self.active:
            return
        
        current_time = time.time() * 1000  # Convert to milliseconds
        
        # Switch algorithms rapidly
        if current_time - self.switch_timer >= self.switch_interval:
            algorithms = ["FCFS", "Round Robin", "Priority", "Dynamic"]
            new_algorithm = random.choice(algorithms)
            simulation.scheduler.set_algorithm(new_algorithm)
            
            self.switch_timer = current_time
            self.switch_count += 1
            
            # Reduce switch interval to increase thrashing
            self.switch_interval = max(200, self.switch_interval - 50)
            
            print(f"🔄 Algorithm switched to {new_algorithm} (switch #{self.switch_count})")
        
        # Auto-stop after 15 seconds
        if time.time() - self.start_time >= 15:
            self.deactivate()

class ProblemScenarioManager:
    """Manages all problem scenarios."""
    
    def __init__(self):
        self.scenarios = {
            "none": None,
            "deadlock": DeadlockScenario(),
            "starvation": StarvationScenario(),
            "priority_inversion": PriorityInversionScenario(),
            "thrashing": ThrashingScenario()
        }
        self.current_scenario = None
    
    def activate_scenario(self, scenario_name):
        """Activate a problem scenario."""
        # Deactivate current scenario
        if self.current_scenario:
            self.current_scenario.deactivate()
        
        # Activate new scenario
        if scenario_name in self.scenarios and scenario_name != "none":
            self.current_scenario = self.scenarios[scenario_name]
            self.current_scenario.activate()
        else:
            self.current_scenario = None
    
    def update(self, simulation):
        """Update the current scenario."""
        if self.current_scenario:
            self.current_scenario.update(simulation)
    
    def get_current_scenario(self):
        """Get the current active scenario name."""
        if self.current_scenario:
            return self.current_scenario.name.lower().replace(" ", "_")
        return "none"
    
    def is_scenario_active(self, scenario_name):
        """Check if a specific scenario is active."""
        return (self.current_scenario and 
                self.current_scenario.name.lower().replace(" ", "_") == scenario_name)
    
    def get_scenario_info(self):
        """Get information about the current scenario."""
        if self.current_scenario:
            return {
                "name": self.current_scenario.name,
                "description": self.current_scenario.description,
                "active": self.current_scenario.is_active()
            }
        return None
