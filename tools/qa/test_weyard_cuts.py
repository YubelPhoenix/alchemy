"""Errands and reports that led nowhere stay out of Weyard; what pays off later stays in."""
from pathlib import Path
SRC=Path(__file__).resolve().parents[2]/'games/tbs/src'
CODE='\n'.join(p.read_text() for p in SRC.rglob('*.c'))
CUT=('MsgWeyardSarahTracksIsaac','MsgWeyardMogallRecordSarahIsaac','MsgWeyardMogallRescueSarahIsaac','MsgWeyardSarahMournhollowIsaac','MsgWeyardSarahGaolReportIsaac','MsgWeyardSarahRouteOffer','MsgWeyardSarahMissingManifest','MsgWeyardAjaReserveFundProposal','FLAG_WEYARD_AJA_INDEPENDENT_ORDERS','FLAG_WEYARD_AJA_LETTER_WARNING_TAKEN','FLAG_WEYARD_AJA_CARGO_ACCOUNT_TAKEN','FLAG_WEYARD_AJA_SUHALLA_RELAY')
KEPT=('MsgWeyardSarahUpperTrace','MsgWeyardSarahStrapFollowup','MsgSarahEscortIsaac','MsgSarahXianWatchPayoff','MsgWeyardSarahReunionReportIsaac','MsgWeyardSarahVenusFallReport','MsgWeyardAjaReserveVial')


def test_dead_ends_are_gone():
    assert [m for m in CUT if m in CODE]==[]


def test_what_pays_off_is_still_told():
    assert [m for m in KEPT if m not in CODE]==[]
