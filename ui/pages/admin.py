from __future__ import annotations

from datetime import datetime

import streamlit as st

from ui.client import ApiRequestError, api_request, show_api_error


def _format_created_at(value: str) -> str:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).strftime(
            "%Y-%m-%d %H:%M UTC"
        )
    except ValueError:
        return value


def render_access_requests() -> None:
    st.title("Access requests")
    st.caption("Approve or reject accounts before they can use the shared workspace.")
    try:
        requests = api_request("GET", "/api/v1/admin/user-requests")
    except ApiRequestError as error:
        show_api_error(error)
        return
    if not isinstance(requests, list):
        st.error("The API returned an unexpected access-request response.")
        return
    if not requests:
        st.success("There are no pending access requests.")
        return

    for request in requests:
        with st.container(border=True):
            user_col, date_col, approve_col, reject_col = st.columns([3, 2, 1, 1])
            user_col.markdown(f"**{request['email']}**")
            date_col.caption(_format_created_at(request["created_at"]))
            if approve_col.button(
                "Approve", key=f"approve_user_{request['user_id']}", type="primary"
            ):
                _review_user_request(request["user_id"], "approve")
            if reject_col.button("Reject", key=f"reject_user_{request['user_id']}"):
                _review_user_request(request["user_id"], "reject")


def _review_user_request(user_id: int, decision: str) -> None:
    try:
        api_request(
            "POST",
            f"/api/v1/admin/user-requests/{user_id}/{decision}",
        )
    except ApiRequestError as error:
        show_api_error(error)
    else:
        st.rerun()
