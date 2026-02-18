"""
Base agent classes and interfaces for the multi-agent system.

Defines the abstract base class that all agents must implement.
"""

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar
from logger import LoggerMixin


# Type variables for input and output types
TInput = TypeVar('TInput')
TOutput = TypeVar('TOutput')


class BaseAgent(ABC, LoggerMixin, Generic[TInput, TOutput]):
    """
    Abstract base class for all agents in the system.
    
    Each agent follows the Single Responsibility Principle and
    performs one specific task in the data storytelling pipeline.
    """
    
    def __init__(self, name: str):
        """
        Initialize the agent.
        
        Args:
            name: Human-readable name for the agent
        """
        self.name = name
        self.logger.info(f"Initializing {self.name}")
    
    @abstractmethod
    def execute(self, input_data: TInput) -> TOutput:
        """
        Execute the agent's main task.
        
        Args:
            input_data: Input data required for the agent's task
        
        Returns:
            Output data produced by the agent
        
        Raises:
            Exception: If the agent encounters an error
        """
        pass
    
    def validate_input(self, input_data: TInput) -> None:
        """
        Validate input data before processing.
        
        Args:
            input_data: Input to validate
        
        Raises:
            ValueError: If input is invalid
        """
        if input_data is None:
            raise ValueError(f"{self.name}: Input data cannot be None")
    
    def __repr__(self) -> str:
        """String representation of the agent."""
        return f"{self.__class__.__name__}(name='{self.name}')"


class AgentException(Exception):
    """Custom exception for agent-related errors."""
    
    def __init__(self, agent_name: str, message: str, original_exception: Exception = None):
        """
        Initialize agent exception.
        
        Args:
            agent_name: Name of the agent that raised the exception
            message: Error message
            original_exception: Original exception if this is a wrapped exception
        """
        self.agent_name = agent_name
        self.original_exception = original_exception
        super().__init__(f"[{agent_name}] {message}")


# Export all agent classes for easy imports
__all__ = [
    'BaseAgent',
    'AgentException',
    'TInput',
    'TOutput',
    'DataUnderstandingAgent',
    'InsightAgent',
    'VisualizationAgent',
    'NarrativeAgent',
    'OrchestratorAgent'
]

