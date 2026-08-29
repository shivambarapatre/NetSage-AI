import streamlit as st
import pandas as pd
import re
from collections import Counter

# ============================================================
# NetSage AI - Network Troubleshooting Assistant
# ============================================================

st.set_page_config(
    page_title="NetSage AI",
    page_icon="🌐",
    layout="wide"
)

# ------------------------------------------------------------
# Sample Troubleshooting Knowledge Base
# ------------------------------------------------------------

CASES = [
    {
        "id": 1,
        "issue": "VLAN",
        "symptom": "PC cannot communicate with another PC in the same VLAN.",
        "show_output": "show vlan brief\nVLAN 20 is missing",
        "fault": "Missing VLAN configuration",
        "osi": "Layer 2",
        "concept": "VLAN",
        "severity": "Medium"
    },
    {
        "id": 2,
        "issue": "VLAN",
        "symptom": "PC in VLAN 30 cannot communicate with another device.",
        "show_output": "show interfaces trunk\nVLAN 30 is not allowed on trunk",
        "fault": "VLAN 30 is not allowed on trunk",
        "osi": "Layer 2",
        "concept": "Trunking",
        "severity": "High"
    },
    {
        "id": 3,
        "issue": "Gateway",
        "symptom": "PC has an IP address but cannot reach devices outside its subnet.",
        "show_output": "ipconfig\nIP: 192.168.10.20\nGateway: 192.168.20.1",
        "fault": "Incorrect default gateway",
        "osi": "Layer 3",
        "concept": "Default Gateway",
        "severity": "High"
    },
    {
        "id": 4,
        "issue": "Gateway",
        "symptom": "PC can communicate locally but cannot reach remote network.",
        "show_output": "ipconfig\nIP: 192.168.1.20\nMask: 255.255.255.0\nGateway: 192.168.2.1",
        "fault": "Gateway mismatch",
        "osi": "Layer 3",
        "concept": "Gateway",
        "severity": "High"
    },
    {
        "id": 5,
        "issue": "DHCP",
        "symptom": "PC receives an automatic 169.254.x.x address.",
        "show_output": "ipconfig\nIP Address: 169.254.10.20",
        "fault": "DHCP server/pool unavailable",
        "osi": "Layer 7",
        "concept": "DHCP",
        "severity": "High"
    },
    {
        "id": 6,
        "issue": "DHCP",
        "symptom": "Some PCs receive IP addresses while others do not.",
        "show_output": "show ip dhcp binding\nLimited bindings",
        "fault": "DHCP pool exhaustion",
        "osi": "Layer 7",
        "concept": "DHCP",
        "severity": "Medium"
    },
    {
        "id": 7,
        "issue": "DNS",
        "symptom": "PC can ping server IP but cannot open the server using its hostname.",
        "show_output": "ping 8.8.8.8\nSuccess\nnslookup server.local\nDNS request timed out",
        "fault": "DNS resolution failure",
        "osi": "Layer 7",
        "concept": "DNS",
        "severity": "Medium"
    },
    {
        "id": 8,
        "issue": "DNS",
        "symptom": "Internet works using IP address but websites do not load by name.",
        "show_output": "ping 8.8.8.8\nSuccess\nnslookup google.com\nServer failed",
        "fault": "Incorrect DNS configuration",
        "osi": "Layer 7",
        "concept": "DNS",
        "severity": "Medium"
    },
    {
        "id": 9,
        "issue": "Routing",
        "symptom": "PC gets IP but cannot reach server in another VLAN.",
        "show_output": "show ip route\nNo route to VLAN 30",
        "fault": "Missing inter-VLAN route",
        "osi": "Layer 3",
        "concept": "Routing",
        "severity": "High"
    },
    {
        "id": 10,
        "issue": "Routing",
        "symptom": "Remote network cannot be reached.",
        "show_output": "show ip route\nNetwork 10.20.0.0/24 not present",
        "fault": "Missing route",
        "osi": "Layer 3",
        "concept": "Routing",
        "severity": "High"
    },
    {
        "id": 11,
        "issue": "Routing",
        "symptom": "Router cannot forward traffic to remote network.",
        "show_output": "show ip route\n% Network not in routing table",
        "fault": "Routing table does not contain destination network",
        "osi": "Layer 3",
        "concept": "Routing",
        "severity": "High"
    },
    {
        "id": 12,
        "issue": "ACL",
        "symptom": "PC can reach gateway but cannot reach server.",
        "show_output": "show access-lists\ndeny ip 192.168.10.0 0.0.0.255 any",
        "fault": "ACL blocking traffic",
        "osi": "Layer 3/4",
        "concept": "ACL",
        "severity": "Critical"
    },
    {
        "id": 13,
        "issue": "ACL",
        "symptom": "Users cannot access web server.",
        "show_output": "show access-lists\naccess-list 100 deny tcp any host 192.168.1.10 eq 80",
        "fault": "ACL blocks HTTP traffic",
        "osi": "Layer 4",
        "concept": "ACL",
        "severity": "High"
    },
    {
        "id": 14,
        "issue": "NAT",
        "symptom": "Internal PC cannot access the Internet.",
        "show_output": "show ip nat translations\nNo translations",
        "fault": "NAT translation is not occurring",
        "osi": "Layer 3",
        "concept": "NAT",
        "severity": "High"
    },
    {
        "id": 15,
        "issue": "NAT",
        "symptom": "Internet connectivity fails for internal users.",
        "show_output": "show ip nat statistics\nInside interfaces: none",
        "fault": "NAT inside interface not configured",
        "osi": "Layer 3",
        "concept": "NAT",
        "severity": "High"
    },
    {
        "id": 16,
        "issue": "Interface",
        "symptom": "PC is unable to communicate with switch.",
        "show_output": "show interfaces status\nFa0/1 disabled",
        "fault": "Interface is administratively down",
        "osi": "Layer 1",
        "concept": "Interface",
        "severity": "High"
    },
    {
        "id": 17,
        "issue": "Interface",
        "symptom": "Link between router and switch is not working.",
        "show_output": "show interfaces GigabitEthernet0/1\nadministratively down",
        "fault": "Interface shutdown",
        "osi": "Layer 1",
        "concept": "Interface",
        "severity": "High"
    },
    {
        "id": 18,
        "issue": "Interface",
        "symptom": "Network connection is unstable.",
        "show_output": "show interfaces\nline protocol is down",
        "fault": "Physical/interface link problem",
        "osi": "Layer 1",
        "concept": "Interface",
        "severity": "High"
    },
    {
        "id": 19,
        "issue": "Wireless",
        "symptom": "Guest Wi-Fi users can access an internal server.",
        "show_output": "show access-lists\nNo guest isolation rule",
        "fault": "Guest isolation failure",
        "osi": "Layer 3/4",
        "concept": "Wireless Security",
        "severity": "Critical"
    },
    {
        "id": 20,
        "issue": "Wireless",
        "symptom": "Wireless client cannot access network resources.",
        "show_output": "show vlan brief\nWireless VLAN missing",
        "fault": "Wireless VLAN configuration missing",
        "osi": "Layer 2",
        "concept": "Wireless",
        "severity": "High"
    },
    {
        "id": 21,
        "issue": "VLAN",
        "symptom": "Switch port cannot communicate with VLAN 20 devices.",
        "show_output": "show interfaces switchport\nAdministrative Mode: static access\nAccess Mode VLAN: 1",
        "fault": "Incorrect access VLAN",
        "osi": "Layer 2",
        "concept": "VLAN",
        "severity": "Medium"
    },
    {
        "id": 22,
        "issue": "VLAN",
        "symptom": "Devices in different VLANs cannot communicate.",
        "show_output": "show interfaces trunk\nTrunk not configured",
        "fault": "Trunk link missing",
        "osi": "Layer 2",
        "concept": "VLAN",
        "severity": "High"
    },
    {
        "id": 23,
        "issue": "DHCP",
        "symptom": "Client receives wrong network configuration.",
        "show_output": "show ip dhcp pool\nNetwork 192.168.20.0/24\nDefault gateway 192.168.10.1",
        "fault": "Incorrect DHCP default gateway",
        "osi": "Layer 7",
        "concept": "DHCP",
        "severity": "High"
    },
    {
        "id": 24,
        "issue": "DNS",
        "symptom": "Hostname cannot be resolved.",
        "show_output": "nslookup server.local\nDNS server unavailable",
        "fault": "DNS server unavailable",
        "osi": "Layer 7",
        "concept": "DNS",
        "severity": "Medium"
    },
    {
        "id": 25,
        "issue": "Routing",
        "symptom": "Router receives packets but cannot forward them.",
        "show_output": "show ip route\nGateway of last resort is not set",
        "fault": "Default route missing",
        "osi": "Layer 3",
        "concept": "Routing",
        "severity": "High"
    },
    {
        "id": 26,
        "issue": "ACL",
        "symptom": "Ping between networks fails after ACL configuration.",
        "show_output": "show access-lists\ndeny icmp any any",
        "fault": "ICMP traffic blocked by ACL",
        "osi": "Layer 3",
        "concept": "ACL",
        "severity": "Medium"
    },
    {
        "id": 27,
        "issue": "NAT",
        "symptom": "Private IP addresses are not translated.",
        "show_output": "show ip nat translations\nInside local: 192.168.1.10\nInside global: none",
        "fault": "NAT rule is missing or incorrect",
        "osi": "Layer 3",
        "concept": "NAT",
        "severity": "High"
    },
    {
        "id": 28,
        "issue": "Interface",
        "symptom": "Switch port is not forwarding traffic.",
        "show_output": "show interfaces status\nPort: Fa0/5\nStatus: err-disabled",
        "fault": "Port is err-disabled",
        "osi": "Layer 2",
        "concept": "Switch Port",
        "severity": "Critical"
    },
    {
        "id": 29,
        "issue": "Wireless",
        "symptom": "Client connects to Wi-Fi but cannot get an IP.",
        "show_output": "DHCP request timeout\nWireless VLAN 40",
        "fault": "DHCP service unavailable for wireless VLAN",
        "osi": "Layer 7",
        "concept": "Wireless DHCP",
        "severity": "High"
    },
    {
        "id": 30,
        "issue": "Gateway",
        "symptom": "PC can ping local devices but not the gateway.",
        "show_output": "ping 192.168.1.1\nRequest timed out",
        "fault": "Gateway/interface connectivity problem",
        "osi": "Layer 3",
        "concept": "Gateway",
        "severity": "High"
    }
]


# ------------------------------------------------------------
# Rule Checker
# ------------------------------------------------------------

def rule_checker(symptom, output):

    text = (symptom + " " + output).lower()

    findings = []

    # Interface checks
    if "administratively down" in text:
        findings.append(
            ("Interface Down",
             "Interface is administratively down.",
             "show interfaces")
        )

    if "shutdown" in text:
        findings.append(
            ("Shutdown Interface",
             "Interface may be shutdown.",
             "show running-config interface")
        )

    if "err-disabled" in text:
        findings.append(
            ("Err-disabled Port",
             "Switch port is in err-disabled state.",
             "show interfaces status")
        )

    # VLAN checks
    if "vlan" in text and "missing" in text:
        findings.append(
            ("Missing VLAN",
             "Required VLAN may not exist.",
             "show vlan brief")
        )

    if "not allowed on trunk" in text:
        findings.append(
            ("Trunk VLAN",
             "Required VLAN is not allowed on trunk.",
             "show interfaces trunk")
        )

    # Gateway
    if "gateway" in text and (
        "wrong" in text or
        "incorrect" in text or
        "mismatch" in text
    ):
        findings.append(
            ("Gateway Mismatch",
             "Default gateway configuration may be incorrect.",
             "ipconfig")
        )

    # DHCP
    if "169.254" in text:
        findings.append(
            ("DHCP Failure",
             "Client received an APIPA address, indicating DHCP may be unavailable.",
             "show ip dhcp binding")
        )

    if "dhcp" in text and (
        "timeout" in text or
        "unavailable" in text
    ):
        findings.append(
            ("DHCP Problem",
             "DHCP service or pool may be unavailable.",
             "show ip dhcp pool")
        )

    # DNS
    if "dns" in text and (
        "timeout" in text or
        "failed" in text or
        "unavailable" in text
    ):
        findings.append(
            ("DNS Failure",
             "DNS resolution may be failing.",
             "nslookup")
        )

    # Routing
    if "no route" in text or "not in routing table" in text:
        findings.append(
            ("Missing Route",
             "Destination network is missing from routing table.",
             "show ip route")
        )

    if "default route missing" in text or "gateway of last resort is not set" in text:
        findings.append(
            ("Default Route",
             "Default route may be missing.",
             "show ip route")
        )

    # ACL
    if "deny" in text and "access-list" in text:
        findings.append(
            ("ACL Blocking",
             "An ACL rule may be blocking required traffic.",
             "show access-lists")
        )

    # NAT
    if "no translations" in text:
        findings.append(
            ("NAT Failure",
             "NAT translations are not being created.",
             "show ip nat translations")
        )

    if "inside interfaces: none" in text:
        findings.append(
            ("NAT Interface",
             "NAT inside interface may not be configured.",
             "show ip nat statistics")
        )

    # Wireless
    if "guest isolation" in text:
        findings.append(
            ("Guest Isolation",
             "Guest network isolation may be incorrectly configured.",
             "show access-lists")
        )

    return findings


# ------------------------------------------------------------
# AI-style Diagnosis Engine
# ------------------------------------------------------------

def ai_diagnosis(symptom, output):

    text = (symptom + " " + output).lower()

    rules = [
        (["169.254", "dhcp"], "DHCP server/pool unavailable",
         "Layer 7", "High", "show ip dhcp pool"),

        (["not allowed on trunk"], "VLAN is not allowed on trunk",
         "Layer 2", "High", "show interfaces trunk"),

        (["vlan", "missing"], "Missing VLAN configuration",
         "Layer 2", "Medium", "show vlan brief"),

        (["administratively down"], "Interface is administratively down",
         "Layer 1", "High", "show interfaces"),

        (["err-disabled"], "Switch port is err-disabled",
         "Layer 2", "Critical", "show interfaces status"),

        (["no route", "routing"], "Missing routing entry",
         "Layer 3", "High", "show ip route"),

        (["not in routing table"], "Missing route",
         "Layer 3", "High", "show ip route"),

        (["access-list", "deny"], "ACL blocking traffic",
         "Layer 3/4", "Critical", "show access-lists"),

        (["dns", "timeout"], "DNS resolution failure",
         "Layer 7", "Medium", "nslookup"),

        (["dns", "failed"], "Incorrect DNS configuration",
         "Layer 7", "Medium", "nslookup"),

        (["no translations"], "NAT translation failure",
         "Layer 3", "High", "show ip nat translations"),

        (["guest", "internal server"], "Guest isolation failure",
         "Layer 3/4", "Critical", "show access-lists"),

        (["gateway", "mismatch"], "Incorrect default gateway",
         "Layer 3", "High", "ipconfig"),
    ]

    for keywords, cause, layer, severity, command in rules:

        if all(keyword in text for keyword in keywords):

            return {
                "root_cause": cause,
                "confidence": "High",
                "osi_layer": layer,
                "severity": severity,
                "evidence": output,
                "next_command": command,
                "fix_steps": generate_fix(cause)
            }

    # Generic fallback
    return {
        "root_cause": "Insufficient evidence to determine exact root cause",
        "confidence": "Low",
        "osi_layer": "Unknown",
        "severity": "Medium",
        "evidence": output,
        "next_command": "show running-config",
        "fix_steps": [
            "Collect additional show-command output.",
            "Check interfaces and VLAN configuration.",
            "Check routing and ACL configuration.",
            "Ask a human network engineer to review the diagnosis."
        ]
    }


# ------------------------------------------------------------
# Fix Generator
# ------------------------------------------------------------

def generate_fix(cause):

    fixes = {

        "DHCP server/pool unavailable": [
            "Check DHCP pool configuration.",
            "Verify DHCP service is available.",
            "Check DHCP relay/helper configuration if required.",
            "Renew the client IP address."
        ],

        "VLAN is not allowed on trunk": [
            "Check trunk configuration.",
            "Verify the required VLAN exists.",
            "Allow the VLAN on the trunk.",
            "Verify using show interfaces trunk."
        ],

        "Missing VLAN configuration": [
            "Create the required VLAN.",
            "Assign the correct switch ports.",
            "Verify using show vlan brief."
        ],

        "Interface is administratively down": [
            "Check the interface status.",
            "Enable the interface if appropriate.",
            "Verify the interface comes up.",
            "Test connectivity again."
        ],

        "Switch port is err-disabled": [
            "Identify the reason for err-disabled state.",
            "Correct the underlying configuration issue.",
            "Recover the interface according to the lab configuration.",
            "Verify interface status."
        ],

        "Missing routing entry": [
            "Check the routing table.",
            "Identify the missing destination network.",
            "Configure the appropriate route.",
            "Verify using show ip route."
        ],

        "Missing route": [
            "Check the routing table.",
            "Add the appropriate route.",
            "Verify next-hop reachability.",
            "Test connectivity."
        ],

        "ACL blocking traffic": [
            "Inspect the ACL.",
            "Identify the deny rule affecting traffic.",
            "Modify the ACL according to the intended security policy.",
            "Verify using show access-lists."
        ],

        "DNS resolution failure": [
            "Check DNS server availability.",
            "Verify the client DNS configuration.",
            "Test using nslookup.",
            "Retest hostname resolution."
        ],

        "Incorrect DNS configuration": [
            "Verify configured DNS server.",
            "Check DNS server availability.",
            "Correct DNS settings if required.",
            "Test hostname resolution."
        ],

        "NAT translation failure": [
            "Check NAT configuration.",
            "Verify inside and outside interfaces.",
            "Check NAT rules.",
            "Verify using show ip nat translations."
        ],

        "Guest isolation failure": [
            "Review guest network policy.",
            "Inspect VLAN mapping.",
            "Check ACL rules.",
            "Ensure guest traffic is isolated from internal resources."
        ],

        "Incorrect default gateway": [
            "Verify the PC IP configuration.",
            "Check the subnet mask.",
            "Verify the correct gateway address.",
            "Retest gateway connectivity."
        ]
    }

    return fixes.get(
        cause,
        [
            "Collect more network evidence.",
            "Check configuration.",
            "Test connectivity.",
            "Request human review."
        ]
    )


# ------------------------------------------------------------
# Save Review
# ------------------------------------------------------------

def save_review(case_id, decision, comment):

    file = "review_log.csv"

    data = {
        "case_id": [case_id],
        "decision": [decision],
        "comment": [comment]
    }

    new_data = pd.DataFrame(data)

    try:
        old_data = pd.read_csv(file)
        new_data = pd.concat([old_data, new_data], ignore_index=True)
    except FileNotFoundError:
        pass

    new_data.to_csv(file, index=False)


# ============================================================
# USER INTERFACE
# ============================================================

st.title("🌐 NetSage AI")
st.subheader("AI-Assisted Network Troubleshooting with Human Review")

st.info(
    "Enter a network symptom and Cisco/Packet Tracer show-command output. "
    "NetSage AI will suggest a diagnosis, evidence, next command and possible fix."
)

# Sidebar

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "AI Troubleshooter",
        "Rule Checker",
        "Case Dataset",
        "Dashboard",
        "Human Review"
    ]
)


# ============================================================
# AI TROUBLESHOOTER
# ============================================================

if page == "AI Troubleshooter":

    st.header("🔍 AI Network Troubleshooter")

    symptom = st.text_area(
        "Network Symptom",
        placeholder="Example: PC gets IP but cannot reach server in VLAN 30."
    )

    show_output = st.text_area(
        "Show Command Output",
        placeholder="Example:\nshow ip route\nNo route to VLAN 30"
    )

    if st.button("🚀 Diagnose Network Problem"):

        if symptom.strip() == "" or show_output.strip() == "":
            st.warning("Please enter both symptom and show-command output.")

        else:

            result = ai_diagnosis(symptom, show_output)

            st.success("Diagnosis Generated")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Confidence",
                    result["confidence"]
                )

            with col2:
                st.metric(
                    "OSI Layer",
                    result["osi_layer"]
                )

            with col3:
                st.metric(
                    "Severity",
                    result["severity"]
                )

            st.subheader("🎯 Likely Root Cause")
            st.write(result["root_cause"])

            st.subheader("📌 Evidence")
            st.code(result["evidence"])

            st.subheader("⌨️ Next Command")
            st.code(result["next_command"])

            st.subheader("🛠️ Suggested Fix")

            for step in result["fix_steps"]:
                st.write("➡️", step)

            st.warning(
                "⚠️ Human review required before accepting or applying any fix."
            )

            st.session_state["last_result"] = result


# ============================================================
# RULE CHECKER
# ============================================================

elif page == "Rule Checker":

    st.header("🧪 Deterministic Rule Checker")

    symptom = st.text_area(
        "Enter Symptom",
        key="rule_symptom"
    )

    output = st.text_area(
        "Enter Show Output",
        key="rule_output"
    )

    if st.button("Run Rule Checker"):

        findings = rule_checker(symptom, output)

        if findings:

            st.success(
                f"{len(findings)} possible configuration issue(s) detected."
            )

            for title, explanation, command in findings:

                with st.expander(title):

                    st.write("**Finding:**")
                    st.write(explanation)

                    st.write("**Recommended command:**")
                    st.code(command)

        else:

            st.info(
                "No common configuration error detected by deterministic rules."
            )


# ============================================================
# CASE DATASET
# ============================================================

elif page == "Case Dataset":

    st.header("📚 Troubleshooting Case Dataset")

    df = pd.DataFrame(CASES)

    st.write(
        f"Total troubleshooting cases: **{len(df)}**"
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    csv_data = df.to_csv(index=False)

    st.download_button(
        "⬇️ Download cases.csv",
        csv_data,
        "cases.csv",
        "text/csv"
    )


# ============================================================
# DASHBOARD
# ============================================================

elif page == "Dashboard":

    st.header("📊 NetSage AI Dashboard")

    df = pd.DataFrame(CASES)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Cases",
            len(df)
        )

    with col2:
        st.metric(
            "Issue Types",
            df["issue"].nunique()
        )

    with col3:
        st.metric(
            "High/Critical Cases",
            len(
                df[
                    df["severity"].isin(
                        ["High", "Critical"]
                    )
                ]
            )
        )

    try:

        review_df = pd.read_csv(
            "review_log.csv"
        )

        agreement = (
            len(
                review_df[
                    review_df["decision"] == "Accepted"
                ]
            )
            / len(review_df)
            * 100
        )

        with col4:
            st.metric(
                "AI Accepted",
                f"{agreement:.1f}%"
            )

    except:

        with col4:
            st.metric(
                "AI Accepted",
                "No reviews"
            )

    st.subheader("Issue Distribution")

    issue_counts = df["issue"].value_counts()

    st.bar_chart(issue_counts)

    st.subheader("Severity Distribution")

    severity_counts = df["severity"].value_counts()

    st.bar_chart(severity_counts)

    st.subheader("OSI Layer Distribution")

    osi_counts = df["osi"].value_counts()

    st.bar_chart(osi_counts)


# ============================================================
# HUMAN REVIEW
# ============================================================

elif page == "Human Review":

    st.header("👨‍💻 Human Review")

    st.write(
        "Every AI diagnosis must be reviewed before acceptance."
    )

    if "last_result" not in st.session_state:

        st.info(
            "Run a diagnosis first from the AI Troubleshooter."
        )

    else:

        result = st.session_state["last_result"]

        st.subheader("AI Diagnosis")

        st.write(
            "**Root Cause:**",
            result["root_cause"]
        )

        st.write(
            "**Confidence:**",
            result["confidence"]
        )

        st.write(
            "**OSI Layer:**",
            result["osi_layer"]
        )

        st.write(
            "**Severity:**",
            result["severity"]
        )

        decision = st.radio(
            "Human Decision",
            [
                "Accepted",
                "Edited",
                "Rejected"
            ]
        )

        comment = st.text_area(
            "Reviewer Comment",
            placeholder="Explain why the diagnosis was accepted, edited or rejected."
        )

        if st.button("Save Review"):

            save_review(
                result["root_cause"],
                decision,
                comment
            )

            st.success(
                "Human review saved successfully."
            )

    st.divider()

    st.subheader("Review History")

    try:

        review_df = pd.read_csv(
            "review_log.csv"
        )

        st.dataframe(
            review_df,
            use_container_width=True
        )

    except:

        st.info(
            "No review records available yet."
        )
