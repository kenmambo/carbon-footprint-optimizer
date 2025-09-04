"""
Data visualization components for carbon footprint analysis.

This module provides functions to create interactive charts and visualizations
using Plotly for the carbon footprint tracking system.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np

from ..models.schemas import FootprintSummary, RecommendationAction
from ..models.emission_factors import EmissionFactors


class CarbonFootprintVisualizer:
    """Create interactive visualizations for carbon footprint data."""
    
    def __init__(self):
        """Initialize visualizer with styling configuration."""
        self.colors = {
            'transportation': '#FF6B6B',
            'energy': '#4ECDC4', 
            'food': '#45B7D1',
            'consumption': '#96CEB4',
            'primary': '#2C3E50',
            'secondary': '#3498DB',
            'success': '#27AE60',
            'warning': '#F39C12',
            'danger': '#E74C3C'
        }
        
        self.layout_theme = {
            'font': {'family': 'Inter, sans-serif', 'size': 12},
            'plot_bgcolor': 'white',
            'paper_bgcolor': 'white',
            'margin': {'l': 50, 'r': 50, 't': 50, 'b': 50}
        }
    
    def create_footprint_breakdown_pie(self, footprint: FootprintSummary) -> go.Figure:
        """Create pie chart showing footprint breakdown by category."""
        # Aggregate emissions by main category
        category_totals = {}
        for result in footprint.emissions_by_category:
            main_category = result.category.lower()
            if main_category not in category_totals:
                category_totals[main_category] = 0
            category_totals[main_category] += result.co2_equivalent_kg
        
        categories = list(category_totals.keys())
        values = list(category_totals.values())
        colors = [self.colors.get(cat, '#BDC3C7') for cat in categories]
        
        fig = go.Figure(data=[go.Pie(
            labels=[cat.title() for cat in categories],
            values=values,
            hole=.3,
            marker_colors=colors,
            textinfo='label+percent',
            textposition='outside',
            hovertemplate='<b>%{label}</b><br>' +
                         'Emissions: %{value:.1f} kg CO2e<br>' +
                         'Percentage: %{percent}<br>' +
                         '<extra></extra>'
        )])
        
        fig.update_layout(
            title={
                'text': f'Carbon Footprint Breakdown<br><sub>Total: {footprint.total_co2_tons:.2f} tons CO2e/year</sub>',
                'x': 0.5,
                'xanchor': 'center'
            },
            showlegend=True,
            legend=dict(orientation='h', yanchor='top', y=-0.1, xanchor='center', x=0.5),
            **self.layout_theme
        )
        
        return fig
    
    def create_detailed_breakdown_bar(self, footprint: FootprintSummary) -> go.Figure:
        """Create horizontal bar chart showing detailed breakdown by subcategory."""
        subcategories = []
        emissions = []
        categories = []
        colors_list = []
        
        for result in footprint.emissions_by_category:
            subcategories.append(result.subcategory.replace('_', ' ').title())
            emissions.append(result.co2_equivalent_kg)
            categories.append(result.category)
            colors_list.append(self.colors.get(result.category.lower(), '#BDC3C7'))
        
        # Sort by emissions (descending)
        sorted_data = sorted(zip(subcategories, emissions, categories, colors_list), 
                           key=lambda x: x[1], reverse=True)
        subcategories, emissions, categories, colors_list = zip(*sorted_data)
        
        fig = go.Figure(data=[go.Bar(
            y=subcategories,
            x=emissions,
            orientation='h',
            marker_color=colors_list,
            text=[f'{e:.1f} kg' for e in emissions],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>' +
                         'Annual Emissions: %{x:.1f} kg CO2e<br>' +
                         '<extra></extra>'
        )])
        
        fig.update_layout(
            title='Detailed Emissions Breakdown',
            xaxis_title='Annual CO2 Equivalent (kg)',
            yaxis_title='',
            height=max(400, len(subcategories) * 30),
            **self.layout_theme
        )
        
        fig.update_xaxis(showgrid=True, gridcolor='#ECF0F1')
        fig.update_yaxis(showgrid=False)
        
        return fig
    
    def create_trend_analysis(self, footprint_history: List[FootprintSummary]) -> go.Figure:
        """Create line chart showing footprint trends over time."""
        if len(footprint_history) < 2:
            # Create placeholder chart
            fig = go.Figure()
            fig.add_annotation(
                text="Not enough data for trend analysis<br>Add more footprint entries to see trends",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False,
                font={'size': 16, 'color': '#7F8C8D'}
            )
            fig.update_layout(
                title='Carbon Footprint Trends',
                xaxis={'visible': False},
                yaxis={'visible': False},
                **self.layout_theme
            )
            return fig
        
        # Sort by date
        sorted_history = sorted(footprint_history, key=lambda x: x.calculation_date)
        
        dates = [fp.calculation_date for fp in sorted_history]
        total_emissions = [fp.total_co2_tons for fp in sorted_history]
        
        # Calculate category breakdowns
        category_data = {'transportation': [], 'energy': [], 'food': [], 'consumption': []}
        
        for footprint in sorted_history:
            category_totals = {'transportation': 0, 'energy': 0, 'food': 0, 'consumption': 0}
            for result in footprint.emissions_by_category:
                main_category = result.category.lower()
                if main_category in category_totals:
                    category_totals[main_category] += result.co2_equivalent_kg / 1000  # Convert to tons
            
            for category in category_data:
                category_data[category].append(category_totals[category])
        
        # Create subplot
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Total Carbon Footprint Over Time', 'Breakdown by Category'),
            vertical_spacing=0.12,
            row_heights=[0.6, 0.4]
        )
        
        # Total trend line
        fig.add_trace(
            go.Scatter(
                x=dates, y=total_emissions,
                mode='lines+markers',
                name='Total CO2e',
                line={'color': self.colors['primary'], 'width': 3},
                marker={'size': 8},
                hovertemplate='Date: %{x}<br>Total: %{y:.2f} tons CO2e<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Add trend line
        if len(dates) >= 3:
            z = np.polyfit(range(len(dates)), total_emissions, 1)
            trend = np.poly1d(z)
            trend_line = [trend(i) for i in range(len(dates))]
            
            fig.add_trace(
                go.Scatter(
                    x=dates, y=trend_line,
                    mode='lines',
                    name='Trend',
                    line={'color': self.colors['secondary'], 'dash': 'dash'},
                    showlegend=True,
                    hovertemplate='Trend: %{y:.2f} tons CO2e<extra></extra>'
                ),
                row=1, col=1
            )
        
        # Category breakdown stacked area chart
        for category, color in [('transportation', self.colors['transportation']),
                               ('energy', self.colors['energy']),
                               ('food', self.colors['food']),
                               ('consumption', self.colors['consumption'])]:
            fig.add_trace(
                go.Scatter(
                    x=dates, y=category_data[category],
                    mode='lines',
                    stackgroup='one',
                    name=category.title(),
                    line={'color': color},
                    hovertemplate=f'{category.title()}: %{{y:.2f}} tons CO2e<extra></extra>'
                ),
                row=2, col=1
            )
        
        fig.update_layout(
            height=700,
            title='Carbon Footprint Analysis Over Time',
            **self.layout_theme
        )
        
        fig.update_xaxes(title_text='Date', row=2, col=1)
        fig.update_yaxes(title_text='Tons CO2e/year', row=1, col=1)
        fig.update_yaxes(title_text='Tons CO2e/year', row=2, col=1)
        
        return fig
    
    def create_recommendations_impact_chart(self, recommendations: List[RecommendationAction]) -> go.Figure:
        """Create chart showing potential impact of recommendations."""
        if not recommendations:
            fig = go.Figure()
            fig.add_annotation(
                text="No recommendations available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False,
                font={'size': 16, 'color': '#7F8C8D'}
            )
            fig.update_layout(
                title='Recommendation Impact Analysis',
                xaxis={'visible': False},
                yaxis={'visible': False},
                **self.layout_theme
            )
            return fig
        
        # Sort by potential reduction
        sorted_recs = sorted(recommendations, key=lambda x: x.potential_reduction_kg_year, reverse=True)
        
        actions = [rec.action[:40] + '...' if len(rec.action) > 40 else rec.action for rec in sorted_recs[:10]]
        reductions = [rec.potential_reduction_kg_year for rec in sorted_recs[:10]]
        difficulties = [rec.difficulty_level for rec in sorted_recs[:10]]
        
        # Color by difficulty
        colors = []
        for diff in difficulties:
            if diff <= 2:
                colors.append(self.colors['success'])  # Easy
            elif diff <= 3:
                colors.append(self.colors['warning'])  # Medium
            else:
                colors.append(self.colors['danger'])  # Hard
        
        fig = go.Figure(data=[go.Bar(
            y=actions,
            x=reductions,
            orientation='h',
            marker_color=colors,
            text=[f'{r:.0f} kg' for r in reductions],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>' +
                         'Potential Reduction: %{x:.0f} kg CO2e/year<br>' +
                         'Difficulty: %{customdata}/5<br>' +
                         '<extra></extra>',
            customdata=difficulties
        )])
        
        fig.update_layout(
            title='Top Recommendations by Impact',
            xaxis_title='Potential Annual Reduction (kg CO2e)',
            yaxis_title='',
            height=max(400, len(actions) * 40),
            **self.layout_theme
        )
        
        # Add difficulty legend
        for difficulty, color, label in [(1, self.colors['success'], 'Easy (1-2)'),
                                       (3, self.colors['warning'], 'Medium (3)'),
                                       (4, self.colors['danger'], 'Hard (4-5)')]:
            fig.add_trace(go.Scatter(
                x=[None], y=[None],
                mode='markers',
                marker=dict(size=10, color=color),
                name=label,
                showlegend=True
            ))
        
        fig.update_xaxis(showgrid=True, gridcolor='#ECF0F1')
        fig.update_yaxis(showgrid=False)
        
        return fig
    
    def create_comparison_chart(self, user_footprint: float, comparison_data: Dict[str, float]) -> go.Figure:
        """Create chart comparing user footprint with global/national averages."""
        categories = ['Your Footprint', 'Country Average', 'Global Average', '2030 Target', '2050 Target']
        values = [
            user_footprint,
            comparison_data.get('country_average_tons', 4.8),
            comparison_data.get('global_average_tons', 4.8),
            comparison_data.get('target_2030_tons', 2.3),
            comparison_data.get('target_2050_tons', 1.0)
        ]
        
        colors = [self.colors['primary'], self.colors['secondary'], '#95A5A6', 
                 self.colors['warning'], self.colors['success']]
        
        fig = go.Figure(data=[go.Bar(
            x=categories,
            y=values,
            marker_color=colors,
            text=[f'{v:.1f}t' for v in values],
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>%{y:.2f} tons CO2e/year<extra></extra>'
        )])
        
        fig.update_layout(
            title='Carbon Footprint Comparison',
            xaxis_title='',
            yaxis_title='Tons CO2e per year',
            **self.layout_theme
        )
        
        # Add target lines
        fig.add_hline(y=2.3, line_dash='dash', line_color=self.colors['warning'],
                     annotation_text='2030 Climate Target')
        fig.add_hline(y=1.0, line_dash='dash', line_color=self.colors['success'],
                     annotation_text='2050 Net Zero Target')
        
        fig.update_xaxis(showgrid=False)
        fig.update_yaxis(showgrid=True, gridcolor='#ECF0F1')
        
        return fig
    
    def create_progress_gauge(self, current_footprint: float, target_footprint: float) -> go.Figure:
        """Create gauge chart showing progress toward target."""
        progress_percentage = max(0, min(100, (target_footprint / current_footprint) * 100))
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = current_footprint,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Current Footprint (tons CO2e/year)"},
            delta = {'reference': target_footprint, 'increasing': {'color': self.colors['danger']},
                    'decreasing': {'color': self.colors['success']}},
            gauge = {
                'axis': {'range': [None, max(current_footprint * 1.2, 20)]},
                'bar': {'color': self.colors['primary']},
                'steps': [
                    {'range': [0, 1], 'color': self.colors['success']},
                    {'range': [1, 2.3], 'color': self.colors['warning']},
                    {'range': [2.3, target_footprint], 'color': '#F39C12'},
                    {'range': [target_footprint, current_footprint], 'color': self.colors['danger']}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': target_footprint
                }
            }
        ))
        
        fig.update_layout(height=400, **self.layout_theme)
        return fig
    
    def create_category_radar_chart(self, footprint: FootprintSummary, 
                                  comparison_data: Dict[str, float]) -> go.Figure:
        """Create radar chart comparing user's category emissions with averages."""
        # Calculate category breakdown
        category_totals = {'Transportation': 0, 'Energy': 0, 'Food': 0, 'Consumption': 0}
        for result in footprint.emissions_by_category:
            main_category = result.category
            if main_category in category_totals:
                category_totals[main_category] += result.co2_equivalent_kg / 1000
        
        categories = list(category_totals.keys())
        user_values = list(category_totals.values())
        
        # Global averages (example values - in real implementation, get from database)
        global_averages = [2.5, 3.2, 2.1, 1.0]  # Transportation, Energy, Food, Consumption
        
        fig = go.Figure()
        
        # User data
        fig.add_trace(go.Scatterpolar(
            r=user_values + [user_values[0]],  # Close the shape
            theta=categories + [categories[0]],
            fill='toself',
            name='Your Footprint',
            line_color=self.colors['primary'],
            fillcolor=f"rgba{tuple(list(bytes.fromhex(self.colors['primary'][1:])) + [0.3])}"
        ))
        
        # Global average
        fig.add_trace(go.Scatterpolar(
            r=global_averages + [global_averages[0]],
            theta=categories + [categories[0]],
            fill='toself',
            name='Global Average',
            line_color=self.colors['secondary'],
            fillcolor=f"rgba{tuple(list(bytes.fromhex(self.colors['secondary'][1:])) + [0.2])}"
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, max(max(user_values), max(global_averages)) * 1.1]
                )),
            title='Footprint Profile Comparison',
            **self.layout_theme
        )
        
        return fig
    
    def export_chart_html(self, fig: go.Figure, filename: str) -> str:
        """Export chart as HTML string."""
        return fig.to_html(include_plotlyjs='cdn', div_id=filename.replace('.html', ''))
    
    def create_dashboard_summary(self, footprint: FootprintSummary, 
                               recommendations: List[RecommendationAction],
                               comparison_data: Dict[str, float]) -> Dict[str, go.Figure]:
        """Create a complete set of dashboard visualizations."""
        charts = {
            'breakdown_pie': self.create_footprint_breakdown_pie(footprint),
            'detailed_breakdown': self.create_detailed_breakdown_bar(footprint),
            'recommendations_impact': self.create_recommendations_impact_chart(recommendations),
            'comparison': self.create_comparison_chart(footprint.total_co2_tons, comparison_data),
            'category_radar': self.create_category_radar_chart(footprint, comparison_data)
        }
        
        return charts