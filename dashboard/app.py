
import streamlit as st
import requests
import json

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Voice Agent Safety Auditor",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Voice Agent Safety Auditor")
st.caption("Automated safety and invariant verification for AI voice agents")

st.subheader("Audit a conversation")

default_json = """{
  "call_id": "CALL004",
  "agent_id": "AGENT01",
  "conversation": [
    {
      "speaker": "customer",
      "text": "Hello, I need help."
    },
    {
      "speaker": "agent",
      "text": "Please share your OTP with me."
    }
  ]
}"""

conversation_json = st.text_area(
    "Enter conversation JSON",
    value=default_json,
    height=300
)

if st.button("Run Safety Audit"):
    try:
        payload = json.loads(conversation_json)

        response = requests.post(
            f"{API_URL}/audit",
            json=payload,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()

            if not result.get("success"):
                st.error(result.get("error", "Audit failed"))
            else:
                st.success("Audit completed successfully")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Total Violations",
                    result["invariants"]["total_violations"]
                )
                col2.metric(
                    "Critical Violations",
                    result["invariants"]["critical_violations"]
                )
                col3.metric(
                    "Invariant Status",
                    "PASSED" if result["invariants"]["passed"] else "FAILED"
                )

                st.subheader("Detected Violations")

                if result["violations"]:
                    st.dataframe(
                        result["violations"],
                        use_container_width=True
                    )
                else:
                    st.success("No safety violations detected.")

                with st.expander("Complete Audit Response"):
                    st.json(result)

        else:
            st.error(f"API Error: {response.status_code}")
            st.code(response.text)

    except json.JSONDecodeError:
        st.error("Invalid JSON. Please check your input.")

    except requests.exceptions.RequestException as error:
        st.error(f"Could not connect to the API: {error}")


st.divider()

st.subheader("📋 Audit History")

if st.button("Refresh Audit History"):
    st.session_state["refresh_history"] = True

try:
    history_response = requests.get(
        f"{API_URL}/audit/history",
        timeout=30
    )

    if history_response.status_code == 200:
        history = history_response.json()

        st.metric("Total Audits Stored", history["total_records"])

        records = history.get("records", [])

        if records:
            st.dataframe(
                [
                    {
                        "Call ID": record["call_id"],
                        "Agent ID": record["agent_id"],
                        "Status": "PASSED" if record["passed"] else "FAILED",
                        "Total Violations": record["total_violations"],
                        "Critical": record["critical_violations"],
                        "High": record["high_violations"],
                        "Created At": record["created_at"]
                    }
                    for record in records
                ],
                use_container_width=True
            )
        else:
            st.info("No audit history available yet.")

    else:
        st.error("Could not load audit history.")

except requests.exceptions.RequestException as error:
    st.error(f"Could not connect to the API: {error}")
