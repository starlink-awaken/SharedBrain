import pytest

from unittest.mock import AsyncMock, patch

pytestmark = pytest.mark.skip(reason="Module not yet implemented (M4)")


import pytest

from organs.D_Governance.organs.committee_hall import RFC, CommitteeHall


@pytest.mark.asyncio
async def test_weighted_voting_logic():
    """验证基于声誉值的加权投票算法。"""
    hall = CommitteeHall()
    rfc = RFC(title="High Impact RFC", description="...", proposer="@Builder")
    rfc_id = hall.submit_rfc(rfc)
    hall.start_deliberation(rfc_id)

    # 模拟声誉值 (D-Economy)
    # @Builder (1.0), @Devil (0.5), @Sage (2.0)
    reputations = {"@Builder": 1.0, "@Devil": 0.5, "@Sage": 2.0}

    with patch(
        "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
    ) as mock_call:

        def side_effect(uri, params):
            if "economy/reputation/get" in uri:
                return {"status": "success", "reputation": reputations.get(params["agent_id"], 0.5)}
            return {"status": "success"}

        mock_call.side_effect = side_effect

        # 投票情况:
        # @Builder: Approve (1.0 weight)
        # @Devil: Reject (0.5 weight)
        # @Sage: Reject (2.0 weight) -> 总权重 Reject 占据优势 (2.5 vs 1.0)
        hall.cast_vote(rfc_id, "@Builder", "approve", "OK")
        hall.cast_vote(rfc_id, "@Devil", "reject", "Risk")
        hall.cast_vote(rfc_id, "@Sage", "reject", "Architectural misalignment")

        # 执行加权投票评估
        # 由于 @Sage 的权重极高且投了反对票，即使 @Builder 赞成，总分也应为拒绝
        result = await hall.evaluate_rfc_weighted(rfc_id)

        assert result is False
