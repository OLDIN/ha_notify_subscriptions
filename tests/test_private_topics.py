"""Topics limited to particular users (allowed_users)."""

import pytest
import voluptuous as vol
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import MockUser

from custom_components.notify_subscriptions.const import DOMAIN

from .conftest import set_topic


@pytest.fixture
async def people(hass: HomeAssistant, add_phone, setup_integration):
    """Two real users, one phone each."""
    phones = {}
    for user_id in ("vlad", "olha"):
        MockUser(id=user_id).add_to_hass(hass)
        phones[user_id] = add_phone(user_id, f"iPhone {user_id}", f"mobile_app_iphone_{user_id}")
    return phones


async def _send(hass: HomeAssistant, topic: str) -> None:
    await hass.services.async_call(DOMAIN, "send", {"topic": topic, "message": "hi"}, blocking=True)


async def _subscribe(hass: HomeAssistant, user: str, topic: str, mode: str) -> None:
    await hass.services.async_call(
        DOMAIN, "set_subscription", {"topic": topic, "mode": mode}, blocking=True, context=Context(user_id=user)
    )


async def test_send_reaches_only_allowed_users(hass: HomeAssistant, people) -> None:
    await set_topic(hass, "parcels", default_mode="all", allowed_users=["vlad"])

    await _send(hass, "parcels")

    assert len(people["vlad"].calls) == 1
    assert people["olha"].calls == []


async def test_old_subscription_is_ignored_then_restored(hass: HomeAssistant, people) -> None:
    await set_topic(hass, "parcels")
    await _subscribe(hass, "olha", "parcels", "all")
    await set_topic(hass, "parcels", allowed_users=["vlad"])
    await _send(hass, "parcels")
    assert people["olha"].calls == []

    await set_topic(hass, "parcels", allowed_users=[])
    await _send(hass, "parcels")

    assert len(people["olha"].calls) == 1


@pytest.mark.parametrize(("action", "data"), [("set_subscription", {"mode": "all"}), ("test", {})])
async def test_hidden_topic_looks_unknown(hass: HomeAssistant, people, action, data) -> None:
    await set_topic(hass, "parcels", allowed_users=["vlad"])

    with pytest.raises(ServiceValidationError, match="^Unknown topic: parcels$"):
        await hass.services.async_call(
            DOMAIN, action, {"topic": "parcels", **data}, blocking=True, context=Context(user_id="olha")
        )


async def test_update_without_field_keeps_restriction(hass: HomeAssistant, people) -> None:
    await set_topic(hass, "parcels", default_mode="all", allowed_users=["vlad"])
    await hass.auth.async_remove_user(await hass.auth.async_get_user("vlad"))

    await set_topic(hass, "parcels", default_mode="all")  # a rename-style update
    await _send(hass, "parcels")

    assert people["olha"].calls == []


@pytest.mark.parametrize("bad", [None, "vlad"])
async def test_non_list_is_rejected(hass: HomeAssistant, people, bad) -> None:
    with pytest.raises(vol.Invalid, match="expected a list"):
        await set_topic(hass, "parcels", allowed_users=bad)


async def test_unknown_user_is_rejected(hass: HomeAssistant, people) -> None:
    with pytest.raises(ServiceValidationError, match="Unknown user: nobody"):
        await set_topic(hass, "parcels", allowed_users=["nobody"])


async def _send_as(hass: HomeAssistant, user: str, topic: str) -> None:
    await hass.services.async_call(
        DOMAIN, "send", {"topic": topic, "message": "hi"}, blocking=True, context=Context(user_id=user)
    )


async def test_outsider_cannot_send_to_a_hidden_topic(hass: HomeAssistant, people) -> None:
    await set_topic(hass, "parcels", default_mode="all", allowed_users=["vlad"])

    with pytest.raises(ServiceValidationError, match="^Unknown topic: parcels$"):
        await _send_as(hass, "olha", "parcels")

    assert people["vlad"].calls == []


async def test_allowed_user_and_admin_can_send(hass: HomeAssistant, people, hass_admin_user) -> None:
    await set_topic(hass, "parcels", default_mode="all", allowed_users=["vlad"])

    await _send_as(hass, "vlad", "parcels")
    # an admin manages the list anyway; API tokens (n8n) usually belong to one
    await _send_as(hass, hass_admin_user.id, "parcels")

    assert len(people["vlad"].calls) == 2


async def test_anyone_can_still_send_to_a_public_topic(hass: HomeAssistant, people) -> None:
    await set_topic(hass, "washer", default_mode="all")

    await _send_as(hass, "olha", "washer")

    assert len(people["vlad"].calls) == 1
