KGraph-TTS: Knowledge Graph-Based Trouble Ticket System
1. Project Overview
KGraph-TTS is a semantic web project that models a telecommunications Trouble Ticket System (TTS) using an OWL ontology. By leveraging Knowledge Graph technologies, this system moves beyond traditional relational databases to represent complex relationships between Customers, Services, Network Elements (BRAS), and Support Teams.

2. Ontology Architecture
The project is built on a custom ontology (final.owx) that defines the lifecycle of a technical issue within an ISP environment.

Core Components:
Classes: Ticket, Service, SupportTeam, Area, NetworkElement, Package, Compensation.

Key Relationships:

hasService: Connects a Ticket to a specific Service Number.

servedBy: Maps a Service to a Network Element (BRAS).

hasSupportTeam: Assigns a Ticket to a specialized technical team.

hasArea: Links infrastructure to geographical locations.

3. Technical Implementation
Format: OWL/XML (.owx).

Modeling Approach: The system uses Annotation Assertions and Object Properties to create a dense web of information, allowing for advanced reasoning and data retrieval.

Reasoning: Supports DL Reasoners (like Pellet or HermiT) to infer service impacts and priority escalations.

4. Analytical Capabilities (SPARQL)
The project includes predefined SPARQL queries to answer critical business questions:

Geographical Analysis: Identify governorates or cities with the highest failure rates.

Systemic Issue Detection: Correlate multiple failures happening on the same network element simultaneously.

Performance Metrics: Calculate Average Resolution Time (ART) per support team and category.

Resource Optimization: Predict optimal team sizing based on hourly ticket volume patterns.

5. Getting Started
Prerequisites
Protégé Desktop (Version 5.0+ recommended).

Java Runtime Environment (JRE).

Installation & Usage
Clone the repository:

Bash

git clone https://github.com/yourusername/KGraph-TTS.git
Open final.owx in Protégé.

Go to the Reasoner menu and select Start Reasoner.

Navigate to the SPARQL Query tab to execute analytical queries (found in the /queries folder).

6. Contributors
Mina Hawarei - Lead Ontology Developer.

Sara Mohamed - Domain Expert & Data Modeling.

7. License
This project is licensed under the MIT License - see the LICENSE file for details.