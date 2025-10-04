#!/usr/bin/env python3
"""
Mock demonstration of the Tender Researcher Agent
Shows sample output without requiring full dependencies
"""

import json
from datetime import datetime
from typing import List, Dict, Any


def create_mock_tender_results():
    """Create mock tender search results for demonstration."""

    mock_results = {
        "query": {
            "keywords": ["BESS"],
            "max_results": 25,
            "include_documents": True,
            "extract_pdf_content": True
        },
        "search_results": [
            {
                "title": "Supply and Installation of Battery Energy Storage System (BESS) for Solar PV Plant",
                "tender_id": "TNEB/BESS/2024/001",
                "url": "https://tntenders.gov.in/nicgep/app?tenderId=TNEB/BESS/2024/001",
                "source": "tntenders",
                "description": "Tamil Nadu Electricity Board invites bids for the supply and installation of 5MW/10MWh Battery Energy Storage System for the solar photovoltaic plant located at Tirunelveli district.",
                "published_date": "2024-09-15T10:00:00Z",
                "closing_date": "2024-10-15T17:00:00Z",
                "estimated_value": "₹8,50,00,000",
                "organization": "Tamil Nadu Electricity Board (TNEB)",
                "location": "Tirunelveli District, Tamil Nadu",
                "status": "active",
                "keywords_matched": ["BESS"]
            },
            {
                "title": "Design, Supply and Commissioning of 2MW Battery Energy Storage System",
                "tender_id": "TN/TANGEDCO/BESS/2024/045",
                "url": "https://tntenders.gov.in/nicgep/app?tenderId=TN/TANGEDCO/BESS/2024/045",
                "source": "tntenders",
                "description": "Tamil Nadu Generation and Distribution Corporation Limited requires design, supply, installation and commissioning of 2MW/4MWh BESS for grid stability and renewable energy integration.",
                "published_date": "2024-09-20T09:30:00Z",
                "closing_date": "2024-10-25T15:00:00Z",
                "estimated_value": "₹3,20,00,000",
                "organization": "Tamil Nadu Generation and Distribution Corporation Ltd (TANGEDCO)",
                "location": "Chennai, Tamil Nadu",
                "status": "active",
                "keywords_matched": ["BESS"]
            },
            {
                "title": "Battery Energy Storage System for Microgrid Application",
                "tender_id": "TNEB/MICROGRID/BESS/2024/089",
                "url": "https://tntenders.gov.in/nicgep/app?tenderId=TNEB/MICROGRID/BESS/2024/089",
                "source": "tntenders",
                "description": "Supply and installation of 500kW/1MWh Battery Energy Storage System for rural electrification microgrid project in Ramanathapuram district.",
                "published_date": "2024-09-10T11:00:00Z",
                "closing_date": "2024-10-10T16:30:00Z",
                "estimated_value": "₹85,00,000",
                "organization": "Tamil Nadu Electricity Board (TNEB)",
                "location": "Ramanathapuram District, Tamil Nadu",
                "status": "active",
                "keywords_matched": ["BESS"]
            },
            {
                "title": "Hybrid Renewable Energy System with BESS Integration",
                "tender_id": "TNRE/BESS/2024/112",
                "url": "https://tntenders.gov.in/nicgep/app?tenderId=TNRE/BESS/2024/112",
                "source": "tntenders",
                "description": "Tamil Nadu Renewable Energy Development Agency seeks proposals for 1MW solar PV system integrated with 500kW/2MWh Battery Energy Storage System.",
                "published_date": "2024-09-05T10:15:00Z",
                "closing_date": "2024-10-20T14:00:00Z",
                "estimated_value": "₹2,10,00,000",
                "organization": "Tamil Nadu Renewable Energy Development Agency (TNREDA)",
                "location": "Coimbatore, Tamil Nadu",
                "status": "active",
                "keywords_matched": ["BESS"]
            },
            {
                "title": "Containerized Battery Energy Storage System for Industrial Use",
                "tender_id": "TIDCO/BESS/IND/2024/067",
                "url": "https://tntenders.gov.in/nicgep/app?tenderId=TIDCO/BESS/IND/2024/067",
                "source": "tntenders",
                "description": "Tamil Nadu Industrial Development Corporation requires containerized 1MW Battery Energy Storage System for industrial park power backup and grid stabilization.",
                "published_date": "2024-09-12T12:00:00Z",
                "closing_date": "2024-10-30T17:00:00Z",
                "estimated_value": "₹1,45,00,000",
                "organization": "Tamil Nadu Industrial Development Corporation (TIDCO)",
                "location": "Chennai, Tamil Nadu",
                "status": "active",
                "keywords_matched": ["BESS"]
            }
        ],
        "detailed_tenders": [
            {
                "tender_id": "TNEB/BESS/2024/001",
                "title": "Supply and Installation of Battery Energy Storage System (BESS) for Solar PV Plant",
                "description": "Complete technical specification and requirements for 5MW/10MWh Battery Energy Storage System including lithium-ion battery modules, PCS, BMS, cooling system, and SCADA integration.",
                "source": "tntenders",
                "url": "https://tntenders.gov.in/nicgep/app?tenderId=TNEB/BESS/2024/001",
                "published_date": "2024-09-15T10:00:00Z",
                "closing_date": "2024-10-15T17:00:00Z",
                "opening_date": "2024-10-16T11:00:00Z",
                "estimated_value": "₹8,50,00,000",
                "tender_value": "₹8,50,00,000",
                "status": "active",
                "category": "energy",
                "organization": "Tamil Nadu Electricity Board (TNEB)",
                "department": "Renewable Energy Division",
                "location": "Tirunelveli District, Tamil Nadu",
                "eligibility_criteria": "The bidder should have successfully executed at least 2 similar projects of minimum 2MW BESS in the last 3 years. Technical qualification: Minimum average annual turnover of ₹50 crores in power sector.",
                "tender_fee": "₹5,000",
                "earnest_money_deposit": "₹8,50,000",
                "documents": [
                    {
                        "title": "Technical Specifications",
                        "url": "https://tntenders.gov.in/docs/TNEB_BESS_2024_001_Specs.pdf",
                        "file_type": "pdf",
                        "size": "2.5 MB"
                    },
                    {
                        "title": "Tender Document",
                        "url": "https://tntenders.gov.in/docs/TNEB_BESS_2024_001_Tender.pdf",
                        "file_type": "pdf",
                        "size": "1.8 MB"
                    }
                ],
                "contact_info": {
                    "email": "tenders@tneb.in",
                    "phone": "+91-44-28520161"
                },
                "keywords_found": ["BESS", "battery", "energy storage", "solar", "lithium-ion"],
                "metadata": {
                    "sector": "Power & Energy",
                    "type": "Supply & Installation",
                    "urgency": "High"
                }
            }
        ],
        "total_found": 5,
        "sources_searched": ["tntenders"],
        "execution_time": 2.34,
        "insights": [
            "Found 5 tender opportunities across 1 sources",
            "Status distribution: 5 active",
            "Total estimated value across all tenders: ₹15,10,00,000",
            "Average tender value: ₹3,02,00,000",
            "Top organizations: Tamil Nadu Electricity Board (TNEB) (3), Tamil Nadu Generation and Distribution Corporation Ltd (TANGEDCO) (1)",
            "Urgent deadlines: 'Supply and Installation of Battery Energy Storage System (BESS) for Solar PV Plant...' (29d), 'Battery Energy Storage System for Microgrid Application...' (19d)",
            "All tenders are currently active with deadlines ranging from 19 to 44 days"
        ],
        "timestamp": "2024-09-21T14:30:00Z"
    }

    return mock_results


def create_mock_analysis_results():
    """Create mock analysis results for demonstration."""

    analysis_results = [
        {
            "tender_id": "TNEB/BESS/2024/001",
            "analysis_type": "validate",
            "result": {
                "is_valid": True,
                "validation_score": 95.0,
                "issues_found": [
                    "Closing date is in the future - good for bidding"
                ],
                "data_completeness": 92.0,
                "quality_score": 88.0
            },
            "confidence": 95.0,
            "recommendations": [
                "Tender data is complete and valid",
                "Consider submitting bid before closing date"
            ]
        },
        {
            "tender_id": "TNEB/BESS/2024/001",
            "analysis_type": "score",
            "result": {
                "overall_score": 82.0,
                "profitability_score": 85.0,
                "competition_score": 60.0,
                "urgency_score": 75.0,
                "complexity_score": 70.0,
                "breakdown": {
                    "profitability": "High value tender with good profit potential",
                    "competition": "Moderate competition due to technical requirements",
                    "urgency": "Time-sensitive opportunity with 29 days remaining",
                    "complexity": "Complex tender requiring specialized expertise"
                }
            },
            "confidence": 82.0,
            "recommendations": [
                "This appears to be a good opportunity - consider bidding",
                "High value project with good profit potential",
                "Technical expertise in BESS required"
            ]
        },
        {
            "tender_id": "TNEB/BESS/2024/001",
            "analysis_type": "categorize",
            "result": {
                "primary_category": "energy",
                "confidence": 95.0,
                "matched_keywords": ["energy", "battery", "storage", "power"]
            },
            "recommendations": [
                "Energy sector tender - focus on power and renewable expertise"
            ]
        },
        {
            "tender_id": "TNEB/BESS/2024/001",
            "analysis_type": "risk_assess",
            "result": {
                "overall_risk": "medium",
                "risk_score": 45,
                "risk_factors": [
                    "High tender value requires significant bonding capacity",
                    "Technical complexity requires specialized expertise"
                ],
                "mitigation_suggestions": [
                    "Ensure sufficient bonding capacity for ₹8.5 crores project",
                    "Partner with established BESS technology providers",
                    "Conduct thorough technical due diligence"
                ]
            },
            "recommendations": [
                "Medium-risk tender with manageable challenges",
                "Prepare strong technical and financial proposals",
                "Consider partnering for specialized expertise"
            ]
        }
    ]

    return analysis_results


def print_demo_output():
    """Print demonstration output showing how the system works."""

    print("=" * 80)
    print("🎯 TENDER RESEARCHER AGENT - DEMO OUTPUT")
    print("=" * 80)
    print()

    # Mock search results
    results = create_mock_tender_results()

    print("📊 SEARCH RESULTS SUMMARY:")
    print("-" * 50)
    print(f"Query: {', '.join(results['query']['keywords'])}")
    print(f"Total tenders found: {results['total_found']}")
    print(f"Sources searched: {', '.join(results['sources_searched'])}")
    print(".2f")
    print()

    print("🏆 TOP INSIGHTS:")
    print("-" * 50)
    for i, insight in enumerate(results['insights'], 1):
        print(f"{i}. {insight}")
    print()

    print("📋 TENDER LISTINGS:")
    print("-" * 50)
    for i, tender in enumerate(results['search_results'], 1):
        print(f"{i}. {tender['title']}")
        print(f"   🏢 Organization: {tender['organization']}")
        print(f"   📍 Location: {tender['location']}")
        print(f"   💰 Value: {tender['estimated_value']}")
        print(f"   ⏰ Closes: {datetime.fromisoformat(tender['closing_date'].replace('Z', '+00:00')).strftime('%d %b %Y')}")
        print(f"   🔗 URL: {tender['url']}")
        print()

    # Mock analysis results
    analysis = create_mock_analysis_results()

    print("🔍 ANALYSIS RESULTS (Sample Tender):")
    print("-" * 50)
    sample_tender = results['detailed_tenders'][0]

    print(f"Tender: {sample_tender['title']}")
    print(f"ID: {sample_tender['tender_id']}")
    print()

    for analysis_result in analysis:
        print(f"📈 {analysis_result['analysis_type'].upper()} ANALYSIS:")
        result = analysis_result['result']

        if analysis_result['analysis_type'] == 'validate':
            print(f"   ✅ Valid: {result['is_valid']}")
            print(".1f")
            print(".1f")
            print(".1f")
            if result['issues_found']:
                print(f"   ⚠️  Issues: {', '.join(result['issues_found'])}")

        elif analysis_result['analysis_type'] == 'score':
            print(".1f")
            breakdown = result['breakdown']
            print(f"   💰 Profitability: {result['profitability_score']}/100 - {breakdown['profitability']}")
            print(f"   🏆 Competition: {result['competition_score']}/100 - {breakdown['competition']}")
            print(f"   ⏰ Urgency: {result['urgency_score']}/100 - {breakdown['urgency']}")
            print(f"   🧠 Complexity: {result['complexity_score']}/100 - {breakdown['complexity']}")

        elif analysis_result['analysis_type'] == 'categorize':
            print(f"   🏷️  Category: {result['primary_category']}")
            print(".1f")
            print(f"   🔍 Keywords: {', '.join(result['matched_keywords'])}")

        elif analysis_result['analysis_type'] == 'risk_assess':
            print(f"   ⚠️  Risk Level: {result['overall_risk'].upper()}")
            print(f"   📊 Risk Score: {result['risk_score']}/100")
            if result['risk_factors']:
                print(f"   🚨 Factors: {', '.join(result['risk_factors'])}")
            if result['mitigation_suggestions']:
                print(f"   💡 Mitigation: {', '.join(result['mitigation_suggestions'])}")

        print(f"   💭 Recommendations: {', '.join(analysis_result['recommendations'])}")
        print()

    print("=" * 80)
    print("🎨 WEB UI DEMONSTRATION:")
    print("=" * 80)
    print()
    print("🌐 Access the web interface at: http://localhost:8000/ui")
    print()
    print("🏠 HOME PAGE FEATURES:")
    print("• Modern, responsive design with Bootstrap styling")
    print("• System statistics dashboard")
    print("• Feature overview with interactive cards")
    print("• Quick access to search functionality")
    print()
    print("🔍 SEARCH PAGE FEATURES:")
    print("• Keyword input with tag system")
    print("• Advanced search options (PDF processing, document analysis)")
    print("• Real-time search progress indicator")
    print("• Results table with sorting and filtering")
    print("• Individual tender analysis capabilities")
    print("• Export to CSV functionality")
    print()
    print("📊 RESULTS DISPLAY:")
    print("• Summary statistics cards")
    print("• Detailed tender listings")
    print("• Status indicators and deadline warnings")
    print("• Direct links to original tender documents")
    print("• One-click analysis for each tender")
    print()
    print("📈 ANALYSIS FEATURES:")
    print("• Validation scoring with detailed breakdowns")
    print("• Opportunity scoring (Profitability, Competition, Urgency, Complexity)")
    print("• Risk assessment with mitigation suggestions")
    print("• Automatic categorization")
    print("• Confidence levels and recommendations")
    print()

    print("=" * 80)
    print("🚀 HOW TO RUN THE FULL SYSTEM:")
    print("=" * 80)
    print()
    print("1. Install dependencies:")
    print("   pip install fastapi uvicorn pydantic requests beautifulsoup4")
    print("   playwright install")
    print()
    print("2. Start the API server:")
    print("   python -m src.api")
    print()
    print("3. Open web interface:")
    print("   http://localhost:8000/ui")
    print()
    print("4. Test the search:")
    print("   Enter 'BESS' in the search box and click 'Search Tenders'")
    print()
    print("📝 API ENDPOINTS:")
    print("• POST /research - Search for tenders")
    print("• POST /analyze - Analyze tender data")
    print("• GET /details - Get tender details")
    print("• GET /ui - Web interface")
    print("• GET /health - Health check")
    print()


if __name__ == "__main__":
    print_demo_output()
