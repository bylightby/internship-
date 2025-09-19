"""
AI Module for Task Management Analytics
Implements intelligent insights and decision-making using LangGraph
"""

from typing import Dict, List, Any, TypedDict
import json
from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Q, Count, Avg
from tasks.models import Task
from users.models import User

# LangGraph imports
from langgraph.graph import StateGraph, END
from langchain.schema import HumanMessage, AIMessage


# Define the state structure for LangGraph workflow
class AIAnalyticsState(TypedDict):
    """State structure for AI analytics workflow"""
    tasks_data: List[Dict[str, Any]]
    user_metrics: Dict[str, Dict[str, Any]]
    system_health: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    priority_analysis: Dict[str, Any]
    performance_scores: Dict[str, Any]
    ai_insights: str
    workflow_step: str


# LangGraph Node 1: Task Analytics Node
class TaskAnalyticsNode:
    """LangGraph node responsible for executing task analytics calculations"""
    
    def __call__(self, state: AIAnalyticsState) -> AIAnalyticsState:
        """Execute task analytics and update state"""
        print("=== LANGGRAPH NODE: Task Analytics ===")
        
        try:
            # Get all tasks with related data
            tasks = Task.objects.select_related('assigned_to', 'assigned_by').all()
            
            # Calculate core metrics
            total_tasks = tasks.count()
            completed_tasks = tasks.filter(status='completed').count()
            overdue_tasks = tasks.filter(
                due_date__lt=timezone.now(), 
                status__in=['pending', 'in_progress']
            ).count()
            active_tasks = tasks.filter(status__in=['pending', 'in_progress']).count()
            
            # Calculate derived metrics
            completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            # Fixed efficiency calculation - should be based on total tasks, not just active
            if total_tasks > 0:
                # Efficiency: how well we're using our total capacity
                # Higher score = better resource utilization
                efficiency_score = min(100, (completed_tasks / total_tasks) * 100)
            else:
                efficiency_score = 0
            
            # Update state with task analytics
            state['system_health'] = {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'overdue_tasks': overdue_tasks,
                'active_tasks': active_tasks,
                'overall_completion_rate': round(completion_rate, 2),
                'efficiency_score': round(efficiency_score, 2),
                'overdue_rate': round((overdue_tasks / total_tasks * 100), 2) if total_tasks > 0 else 0
            }
            
            state['workflow_step'] = "task_analytics_completed"
            print(f"Task analytics completed: {total_tasks} total, {completed_tasks} completed, {overdue_tasks} overdue")
            
        except Exception as e:
            print(f"Error in task analytics node: {str(e)}")
            state['workflow_step'] = "task_analytics_error"
            raise
        
        return state


# LangGraph Node 2: User Performance Node
class UserPerformanceNode:
    """LangGraph node responsible for executing user performance calculations"""
    
    def __call__(self, state: AIAnalyticsState) -> AIAnalyticsState:
        """Execute user performance analysis and update state"""
        print("=== LANGGRAPH NODE: User Performance ===")
        
        try:
            # Get all tasks for user analysis
            tasks = Task.objects.select_related('assigned_to', 'assigned_by').all()
            user_metrics = {}
            
            # First, get all users to ensure everyone has metrics (even if they have no tasks)
            from django.contrib.auth import get_user_model
            User = get_user_model()
            all_users = User.objects.all()
            
            # Initialize metrics for all users
            for user in all_users:
                user_metrics[user.id] = {
                    'user': {
                        'id': user.id,
                        'name': f"{user.first_name} {user.last_name}",
                        'role': user.role
                    },
                    'total_assigned': 0,
                    'completed': 0,
                    'overdue': 0,
                    'in_progress': 0,
                    'pending': 0,
                    'completion_rate': 0,
                    'performance_score': 0
                }
            
            # Calculate user-based metrics from tasks
            print(f"Processing {len(tasks)} tasks for user metrics...")
            for task in tasks:
                if task.assigned_to:
                    user_id = task.assigned_to.id
                    print(f"Task {task.id} assigned to user {user_id} ({task.assigned_to.first_name} {task.assigned_to.last_name})")
                    
                    # Count tasks by status
                    user_metrics[user_id]['total_assigned'] += 1
                    
                    if task.status == 'completed':
                        user_metrics[user_id]['completed'] += 1
                    elif task.status == 'in_progress':
                        user_metrics[user_id]['in_progress'] += 1
                    elif task.status == 'pending':
                        user_metrics[user_id]['pending'] += 1
                    
                    # Check for overdue tasks
                    if task.due_date and task.due_date < timezone.now() and task.status != 'completed':
                        user_metrics[user_id]['overdue'] += 1
                else:
                    print(f"Task {task.id} has no assigned_to user")
            
            print(f"Final user metrics created for {len(user_metrics)} users:")
            for user_id, metrics in user_metrics.items():
                print(f"  User {user_id}: {metrics['user']['name']} - {metrics['total_assigned']} tasks assigned")
            
            # Calculate completion rates and performance scores
            for user_data in user_metrics.values():
                if user_data['total_assigned'] > 0:
                    user_data['completion_rate'] = round(
                        (user_data['completed'] / user_data['total_assigned']) * 100, 2
                    )
                    
                    # Performance score based on completion rate and overdue tasks
                    base_score = user_data['completion_rate']
                    overdue_penalty = user_data['overdue'] * 10
                    user_data['performance_score'] = max(0, min(100, base_score - overdue_penalty))
                else:
                    user_data['completion_rate'] = 0
                    user_data['performance_score'] = 0
            
            state['user_metrics'] = user_metrics
            state['workflow_step'] = "user_performance_completed"
            print(f"User performance analysis completed for {len(user_metrics)} users")
            
        except Exception as e:
            print(f"Error in user performance node: {str(e)}")
            state['workflow_step'] = "user_performance_error"
            raise
        
        return state


# LangGraph Node 3: Priority Analysis Node
class PriorityAnalysisNode:
    """LangGraph node responsible for executing priority analysis calculations"""
    
    def __call__(self, state: AIAnalyticsState) -> AIAnalyticsState:
        """Execute priority analysis and update state"""
        print("=== LANGGRAPH NODE: Priority Analysis ===")
        
        try:
            # Get tasks for priority analysis
            tasks = Task.objects.select_related('assigned_to', 'assigned_by').all()
            
            # Analyze priority-based metrics
            high_priority_delayed = tasks.filter(
                priority__in=['high', 'urgent'],
                due_date__lt=timezone.now(),
                status__in=['pending', 'in_progress']
            ).count()
            
            medium_priority_delayed = tasks.filter(
                priority='medium',
                due_date__lt=timezone.now(),
                status__in=['pending', 'in_progress']
            ).count()
            
            # Tasks needing attention (overdue or high priority)
            tasks_needing_attention = tasks.filter(
                Q(due_date__lt=timezone.now(), status__in=['pending', 'in_progress']) |
                Q(priority__in=['high', 'urgent'], status__in=['pending', 'in_progress'])
            ).count()
            
            state['priority_analysis'] = {
                'high_priority_delayed': high_priority_delayed,
                'medium_priority_delayed': medium_priority_delayed,
                'tasks_needing_attention': tasks_needing_attention
            }
            
            state['workflow_step'] = "priority_analysis_completed"
            print(f"Priority analysis completed: {high_priority_delayed} high priority delayed")
            
        except Exception as e:
            print(f"Error in priority analysis node: {str(e)}")
            state['workflow_step'] = "priority_analysis_error"
            raise
        
        return state


# LangGraph Node 4: AI Recommendations Node
class AIRecommendationsNode:
    """LangGraph node responsible for generating AI recommendations"""
    
    def __call__(self, state: AIAnalyticsState) -> AIAnalyticsState:
        """Generate AI recommendations and update state"""
        print("=== LANGGRAPH NODE: AI Recommendations ===")
        
        try:
            recommendations = []
            
            # User performance recommendations
            # Note: These will be filtered by role in the backend views
            for user_data in state['user_metrics'].values():
                if user_data['performance_score'] < 60:
                    recommendations.append({
                        'type': 'warning',
                        'message': f"{user_data['user']['name']} has performance score below 60%.",
                        'action': 'Provide additional support and training',
                        'priority': 'medium',
                        'impact': 'positive',
                        'user_id': user_data['user']['id'],  # Add user ID for filtering
                        'user_role': user_data['user']['role']  # Add user role for filtering
                    })
                elif user_data['performance_score'] >= 80:
                    recommendations.append({
                        'type': 'success',
                        'message': f"{user_data['user']['name']} is performing excellently.",
                        'action': 'Recognize and reward high performers',
                        'priority': 'low',
                        'impact': 'positive',
                        'user_id': user_data['user']['id'],  # Add user ID for filtering
                        'user_role': user_data['user']['role']  # Add user role for filtering
                    })
            
            # System health recommendations
            if state['system_health']['overall_completion_rate'] < 50:
                recommendations.append({
                    'type': 'warning',
                    'message': 'Overall completion rate is below 50%.',
                    'action': 'Review task assignment and resource allocation',
                    'priority': 'high',
                    'impact': 'moderate'
                })
            
            # Efficiency recommendations
            if state['system_health']['efficiency_score'] < 60:
                recommendations.append({
                    'type': 'info',
                    'message': 'System efficiency can be improved.',
                    'action': 'Optimize workflow and reduce bottlenecks',
                    'priority': 'medium',
                    'impact': 'moderate'
                })
            
            state['recommendations'] = recommendations
            state['workflow_step'] = "ai_recommendations_completed"
            print(f"AI recommendations generated: {len(recommendations)} recommendations")
            
        except Exception as e:
            print(f"Error in AI recommendations node: {str(e)}")
            state['workflow_step'] = "ai_recommendations_error"
            raise
        
        return state


# LangGraph Node 5: AI Insights Node
class AIInsightsNode:
    """LangGraph node responsible for generating natural language insights"""
    
    def __call__(self, state: AIAnalyticsState) -> AIAnalyticsState:
        """Generate AI insights and update state"""
        print("=== LANGGRAPH NODE: AI Insights ===")
        
        try:
            insights_parts = []
            
            # System overview
            completion_rate = state['system_health']['overall_completion_rate']
            if completion_rate >= 80:
                insights_parts.append("Your task management system is performing excellently with a high completion rate.")
            elif completion_rate >= 60:
                insights_parts.append("Your system shows good performance with room for improvement.")
            else:
                insights_parts.append("Your system needs attention to improve task completion rates.")
            
            # Overdue tasks insight
            overdue_count = state['system_health']['overdue_tasks']
            if overdue_count > 0:
                insights_parts.append(f"There are {overdue_count} overdue tasks requiring immediate attention.")
            
            # User performance insight
            if state['user_metrics']:
                avg_performance = sum(m['performance_score'] for m in state['user_metrics'].values()) / len(state['user_metrics'])
                if avg_performance >= 80:
                    insights_parts.append("Your team is performing at an excellent level overall.")
                elif avg_performance >= 60:
                    insights_parts.append("Your team shows good performance with some areas for improvement.")
                else:
                    insights_parts.append("Your team may benefit from additional support and training.")
            
            # Priority insight
            high_priority_delayed = state['priority_analysis']['high_priority_delayed']
            if high_priority_delayed > 0:
                insights_parts.append(f"Critical: {high_priority_delayed} high-priority tasks are delayed and need urgent resolution.")
            
            # Compile final insights
            ai_insights = " ".join(insights_parts)
            if not ai_insights:
                ai_insights = "System analysis completed. All metrics are within normal ranges."
            
            state['ai_insights'] = ai_insights
            state['workflow_step'] = "ai_insights_completed"
            print(f"AI insights generated: {len(ai_insights)} characters")
            
        except Exception as e:
            print(f"Error in AI insights node: {str(e)}")
            state['workflow_step'] = "ai_insights_error"
            raise
        
        return state


def create_ai_analytics_workflow() -> StateGraph:
    """Create the LangGraph workflow for AI analytics"""
    print("=== CREATING LANGGRAPH WORKFLOW ===")
    
    # Create the workflow graph
    workflow = StateGraph(AIAnalyticsState)
    
    # Add nodes to the workflow
    workflow.add_node("task_analytics", TaskAnalyticsNode())
    workflow.add_node("user_performance", UserPerformanceNode())
    workflow.add_node("priority_analysis", PriorityAnalysisNode())
    workflow.add_node("ai_recommendations", AIRecommendationsNode())
    workflow.add_node("ai_insights", AIInsightsNode())
    
    # Define the workflow flow
    workflow.set_entry_point("task_analytics")
    workflow.add_edge("task_analytics", "user_performance")
    workflow.add_edge("user_performance", "priority_analysis")
    workflow.add_edge("priority_analysis", "ai_recommendations")
    workflow.add_edge("ai_recommendations", "ai_insights")
    workflow.add_edge("ai_insights", END)
    
    print("=== LANGGRAPH WORKFLOW CREATED SUCCESSFULLY ===")
    return workflow


def run_ai_analytics():
    """Run the complete AI analytics workflow using LangGraph"""
    
    try:
        print("=== STARTING LANGGRAPH AI ANALYTICS WORKFLOW ===")
        
        # Initialize the LangGraph workflow
        workflow = create_ai_analytics_workflow()
        compiled_workflow = workflow.compile()
        
        # Initialize state
        initial_state = {
            'tasks_data': [],
            'user_metrics': {},
            'system_health': {},
            'recommendations': [],
            'priority_analysis': {},
            'performance_scores': {},
            'ai_insights': '',
            'workflow_step': 'initialized'
        }
        
        print("=== EXECUTING LANGGRAPH WORKFLOW ===")
        
        # Execute the workflow
        final_state = compiled_workflow.invoke(initial_state)
        
        print("=== LANGGRAPH WORKFLOW EXECUTED SUCCESSFULLY ===")
        print(f"Final workflow step: {final_state.get('workflow_step', 'unknown')}")
        
        return final_state
        
    except Exception as e:
        print(f"Error running LangGraph AI analytics workflow: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


# Example usage and testing
if __name__ == "__main__":
    # Test the AI workflow
    result = run_ai_analytics()
    if result:
        print("AI Analytics Result:")
        print(json.dumps(result, indent=2, default=str))
    else:
        print("AI Analytics failed")


# =============================================================================
# AI MODULE JSON OUTPUT DOCUMENTATION
# =============================================================================
"""
AI Module Standardized Output Format Documentation

This section defines the standardized JSON output format for the AI analytics module,
ensuring consistency across all endpoints and facilitating downstream integration.

## API Endpoint: /ai_analytics/
Method: GET
Authentication: Required (JWT Token)

## Response Structure:

{
    "summary": {
        "total_tasks": int,           // Total number of tasks in the system
        "completed_tasks": int,        // Number of completed tasks
        "overdue_tasks": int,         // Number of overdue tasks
        "active_tasks": int           // Number of active (pending + in_progress) tasks
    },
    "user_performance": [             // Array of user performance metrics
        {
            "user": {
                "id": int,            // User ID
                "name": string,       // Full name (first_name + last_name)
                "role": string        // User role (admin, supervisor, intern)
            },
            "total_assigned": int,    // Total tasks assigned to user
            "completed": int,         // Number of completed tasks
            "overdue": int,           // Number of overdue tasks
            "in_progress": int,       // Number of in-progress tasks
            "pending": int,           // Number of pending tasks
            "completion_rate": float, // Completion percentage (0-100)
            "performance_score": float // AI-calculated performance score (0-100)
        }
    ],
    "system_health": {
        "total_tasks": int,           // Total tasks in system
        "completed_tasks": int,       // Completed tasks count
        "overdue_tasks": int,        // Overdue tasks count
        "active_tasks": int,         // Active tasks count
        "overall_completion_rate": float, // System-wide completion rate (0-100)
        "efficiency_score": float,   // Resource utilization efficiency (0-100)
        "overdue_rate": float        // Percentage of overdue tasks (0-100)
    },
    "priority_analysis": {
        "high_priority_delayed": int,    // High/urgent priority delayed tasks
        "medium_priority_delayed": int,  // Medium priority delayed tasks
        "tasks_needing_attention": int   // Total tasks requiring attention
    },
    "recommendations": [              // Array of AI-generated recommendations
        {
            "type": string,           // Recommendation type: "urgent", "warning", "success", "info"
            "message": string,        // Human-readable recommendation message
            "action": string,         // Suggested action to take
            "priority": string,       // Priority level: "high", "medium", "low"
            "impact": string          // Expected impact: "critical", "moderate", "positive"
        }
    ],
    "ai_insights": string,           // Natural language summary of system performance
    "workflow_status": string,       // LangGraph workflow execution status
    "generated_at": string,         // ISO timestamp of analysis generation
    "ai_technology": string         // Technology used: "LangGraph Workflow"
}

## Example Response:

{
    "summary": {
        "total_tasks": 14,
        "completed_tasks": 10,
        "overdue_tasks": 0,
        "active_tasks": 4
    },
    "user_performance": [
        {
            "user": {
                "id": 1,
                "name": "John Doe",
                "role": "intern"
            },
            "total_assigned": 8,
            "completed": 6,
            "overdue": 0,
            "in_progress": 1,
            "pending": 1,
            "completion_rate": 75.0,
            "performance_score": 75.0
        }
    ],
    "system_health": {
        "total_tasks": 14,
        "completed_tasks": 10,
        "overdue_tasks": 0,
        "active_tasks": 4,
        "overall_completion_rate": 71.43,
        "efficiency_score": 71.43,
        "overdue_rate": 0.0
    },
    "priority_analysis": {
        "high_priority_delayed": 0,
        "medium_priority_delayed": 0,
        "tasks_needing_attention": 0
    },
    "recommendations": [
        {
            "type": "success",
            "message": "John Doe is performing excellently.",
            "action": "Recognize and reward high performers",
            "priority": "low",
            "impact": "positive"
        }
    ],
    "ai_insights": "Your task management system is performing excellently with a high completion rate. Your team is performing at an excellent level overall.",
    "workflow_status": "ai_insights_completed",
    "generated_at": "2024-01-15T10:30:00.000Z",
    "ai_technology": "LangGraph Workflow"
}

## Field Descriptions:

### Summary Section:
- total_tasks: Complete count of all tasks in the system
- completed_tasks: Tasks marked as completed
- overdue_tasks: Tasks past due date and not completed
- active_tasks: Tasks currently in progress or pending

### User Performance Section:
- completion_rate: Percentage of user's completed tasks (0-100)
- performance_score: AI-weighted score considering completion rate and overdue penalties (0-100)

### System Health Section:
- overall_completion_rate: System-wide task completion percentage
- efficiency_score: Resource utilization efficiency (0-100, never exceeds 100%)
- overdue_rate: Percentage of system tasks that are overdue

### Priority Analysis Section:
- high_priority_delayed: Critical tasks that are overdue
- medium_priority_delayed: Medium priority overdue tasks
- tasks_needing_attention: Total count of tasks requiring immediate attention

### Recommendations Section:
- type: Categorizes recommendation urgency and nature
- priority: Indicates action priority level
- impact: Expected outcome of following the recommendation

### AI Insights Section:
- ai_insights: Natural language summary generated by AI analysis
- workflow_status: Current status of LangGraph workflow execution
- generated_at: Timestamp when analysis was performed
- ai_technology: Technology stack used for analysis

## Error Response Format:

{
    "error": string,                 // Error message describing what went wrong
    "status": int                    // HTTP status code
}

## Usage Notes:

1. All percentage values are floats between 0.0 and 100.0
2. All counts are non-negative integers
3. Timestamps are in ISO 8601 format
4. Performance scores are capped at 100 (never exceed 100%)
5. Efficiency scores represent resource utilization, not just completion rates
6. Recommendations are prioritized by urgency and potential impact
7. AI insights provide human-readable analysis summaries
8. Workflow status indicates LangGraph execution progress

## Integration Guidelines:

- Use summary section for dashboard overviews
- Display user_performance in team management views
- Show system_health metrics in executive dashboards
- Present recommendations as actionable insights
- Use ai_insights for natural language reporting
- Monitor workflow_status for system health
- Cache generated_at for freshness indicators
"""
