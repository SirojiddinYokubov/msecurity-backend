""" This module contains the utility functions for the courses app. """

import json

import requests

from core.settings import config, logger


def vdocipher_otp(video_id, user=None):
    """Method to get the vdocipher otp with proper structure."""

    logger.debug(
        "Vdocipher OTP request is called. video_id: %s, user: %s", video_id, user
    )

    url = f"https://dev.vdocipher.com/api/videos/{video_id}/otp"
    headers = {
        "Accept": "application/json",
        "Authorization": f"Apisecret {config('VDOCIPHER_API_KEY')}",
        "Content-Type": "application/json",
    }

    data = (
        {}
        if user is None
        else {
            "annotate": '[{"type":"rtext","text":"%s","alpha":0.60,"color":"0xFF0000","size":20,"interval":5000}]'  # pylint: disable=line-too-long
            % user.username
        }
    )

    logger.debug(
        "Vdocipher OTP request -> url: %s headers: %s data: %s", url, headers, data
    )
    try:
        response = requests.post(
            url, headers=headers, data=json.dumps(data), timeout=60
        )
        response.raise_for_status()
        response_data = response.json()
        otp = response_data.get("otp")
        playback_info = response_data.get("playbackInfo")
        return otp, playback_info
    except requests.exceptions.RequestException as exc:
        logger.error("Vdocipher OTP request error: %s", exc)
        return None, None
