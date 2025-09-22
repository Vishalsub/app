"""
service_manager.py

Central service manager that coordinates all backend services and provides
a unified interface for the UI to interact with different functionalities.
"""

import logging
from typing import Dict, Any, Optional
from pathlib import Path

from .dispatcher import Dispatcher
from .device_service import DeviceService
from .dataset_service import DatasetService
from .training_service import TrainingService
from .control_service import ControlService
from .automation_service import AutomationService
from .lerobot_service import LeRobotService


class ServiceManager:
    """Central manager for all backend services."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.logger = logging.getLogger(__name__)
        
        # Initialize dispatcher
        self.dispatcher = Dispatcher()
        
        # Initialize services
        self.device_service = DeviceService()
        self.dataset_service = DatasetService()
        self.training_service = TrainingService()
        self.control_service = ControlService()
        self.automation_service = AutomationService()
        self.lerobot_service = LeRobotService(data_dir)
        
        # Service registry for easy access
        self.services = {
            'device': self.device_service,
            'dataset': self.dataset_service,
            'training': self.training_service,
            'control': self.control_service,
            'automation': self.automation_service,
            'lerobot': self.lerobot_service
        }
        
        self.logger.info("ServiceManager initialized with all services")
    
    def start_all_services(self):
        """Start all backend services."""
        try:
            for service_name, service in self.services.items():
                service.start()
                self.logger.info(f"Started {service_name} service")
        except Exception as e:
            self.logger.error(f"Error starting services: {e}")
            raise
    
    def stop_all_services(self):
        """Stop all backend services."""
        try:
            for service_name, service in self.services.items():
                service.stop()
                self.logger.info(f"Stopped {service_name} service")
        except Exception as e:
            self.logger.error(f"Error stopping services: {e}")
    
    def get_service(self, service_name: str):
        """Get a specific service by name."""
        return self.services.get(service_name)
    
    # Control Service Methods
    def start_robot_control(self) -> bool:
        """Start robot control functionality."""
        try:
            # Send start_control command to the control service
            success = self.dispatcher.send_command("start_control", {})
            if success:
                self.logger.info("Robot control command sent successfully")
            return success
        except Exception as e:
            self.logger.error(f"Error starting robot control: {e}")
            return False
    
    def stop_robot_control(self) -> bool:
        """Stop robot control functionality."""
        try:
            # Send stop_control command to the control service
            success = self.dispatcher.send_command("stop_control", {})
            if success:
                self.logger.info("Robot control stop command sent successfully")
            return success
        except Exception as e:
            self.logger.error(f"Error stopping robot control: {e}")
            return False
    
    def get_robot_status(self) -> Dict[str, Any]:
        """Get current robot status."""
        try:
            # For now, return a simple status
            return {"status": "running", "message": "Control service active"}
        except Exception as e:
            self.logger.error(f"Error getting robot status: {e}")
            return {"status": "error", "message": str(e)}
    
    # Dataset Service Methods
    def get_datasets(self) -> list:
        """Get list of available datasets."""
        try:
            return self.dataset_service.get_datasets()
        except Exception as e:
            self.logger.error(f"Error getting datasets: {e}")
            return []
    
    def create_dataset(self, name: str, description: str = "") -> bool:
        """Create a new dataset."""
        try:
            return self.dataset_service.create_dataset(name, description)
        except Exception as e:
            self.logger.error(f"Error creating dataset: {e}")
            return False
    
    def delete_dataset(self, dataset_id: str) -> bool:
        """Delete a dataset."""
        try:
            return self.dataset_service.delete_dataset(dataset_id)
        except Exception as e:
            self.logger.error(f"Error deleting dataset: {e}")
            return False
    
    # Training Service Methods
    def start_training(self, dataset_id: str, model_config: Dict[str, Any]) -> bool:
        """Start AI model training."""
        try:
            return self.training_service.start_training(dataset_id, model_config)
        except Exception as e:
            self.logger.error(f"Error starting training: {e}")
            return False
    
    def stop_training(self) -> bool:
        """Stop current training."""
        try:
            return self.training_service.stop_training()
        except Exception as e:
            self.logger.error(f"Error stopping training: {e}")
            return False
    
    def get_training_status(self) -> Dict[str, Any]:
        """Get current training status."""
        try:
            return self.training_service.get_status()
        except Exception as e:
            self.logger.error(f"Error getting training status: {e}")
            return {"status": "error", "message": str(e)}
    
    # Device Service Methods
    def get_connected_devices(self) -> list:
        """Get list of connected devices."""
        try:
            return self.device_service.get_connected_devices()
        except Exception as e:
            self.logger.error(f"Error getting connected devices: {e}")
            return []
    
    def calibrate_device(self, device_id: str) -> bool:
        """Calibrate a specific device."""
        try:
            return self.device_service.calibrate_device(device_id)
        except Exception as e:
            self.logger.error(f"Error calibrating device: {e}")
            return False
    
    # Automation Service Methods
    def start_automation(self, script_name: str) -> bool:
        """Start automation script."""
        try:
            return self.automation_service.start_script(script_name)
        except Exception as e:
            self.logger.error(f"Error starting automation: {e}")
            return False
    
    def stop_automation(self) -> bool:
        """Stop current automation."""
        try:
            return self.automation_service.stop_script()
        except Exception as e:
            self.logger.error(f"Error stopping automation: {e}")
            return False
    
    def get_automation_status(self) -> Dict[str, Any]:
        """Get current automation status."""
        try:
            return self.automation_service.get_status()
        except Exception as e:
            self.logger.error(f"Error getting automation status: {e}")
            return {"status": "error", "message": str(e)}
    
    # LeRobot Service Methods
    def connect_robot(self, port: str = "/dev/ttyUSB0") -> bool:
        """Connect to the SO-101 robot using LeRobot."""
        try:
            return self.lerobot_service.connect_robot(port)
        except Exception as e:
            self.logger.error(f"Error connecting robot: {e}")
            return False
    
    def disconnect_robot(self) -> bool:
        """Disconnect from the robot."""
        try:
            return self.lerobot_service.disconnect_robot()
        except Exception as e:
            self.logger.error(f"Error disconnecting robot: {e}")
            return False
    
    def get_robot_status(self) -> Dict[str, Any]:
        """Get current robot status."""
        try:
            return self.lerobot_service.get_robot_status()
        except Exception as e:
            self.logger.error(f"Error getting robot status: {e}")
            return {"error": str(e)}
    
    def start_recording(self, episode_name: str) -> bool:
        """Start recording a new episode."""
        try:
            return self.lerobot_service.start_recording(episode_name)
        except Exception as e:
            self.logger.error(f"Error starting recording: {e}")
            return False
    
    def stop_recording(self) -> bool:
        """Stop recording the current episode."""
        try:
            return self.lerobot_service.stop_recording()
        except Exception as e:
            self.logger.error(f"Error stopping recording: {e}")
            return False
    
    def get_available_datasets(self) -> list:
        """Get list of available datasets."""
        try:
            return self.lerobot_service.get_available_datasets()
        except Exception as e:
            self.logger.error(f"Error getting datasets: {e}")
            return []
    
    def load_dataset(self, dataset_name: str) -> bool:
        """Load a specific dataset."""
        try:
            return self.lerobot_service.load_dataset(dataset_name)
        except Exception as e:
            self.logger.error(f"Error loading dataset: {e}")
            return False
    
    def train_policy(self, dataset_name: str, policy_name: str = "so101_policy") -> bool:
        """Train a policy using the specified dataset."""
        try:
            return self.lerobot_service.train_policy(dataset_name, policy_name)
        except Exception as e:
            self.logger.error(f"Error training policy: {e}")
            return False
    
    def load_policy(self, policy_name: str) -> bool:
        """Load a trained policy."""
        try:
            return self.lerobot_service.load_policy(policy_name)
        except Exception as e:
            self.logger.error(f"Error loading policy: {e}")
            return False
