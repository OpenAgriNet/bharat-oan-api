"""
Tools for the BharatVistaar AI Agent.
"""

# from agents.tools.search_beckn import search_documents

from dataclasses import replace

from pydantic_ai import Tool
from helpers.gemma_schema import gemma_compatible
from agents.tools.ffs import ffs_send_otp, ffs_verify_otp, ffs_get_entitlement, ffs_find_shops, ffs_create_booking

from agents.tools.amul_vistaar import call_amul_vistaar_network
from agents.tools.bihar_vistaar import (
    call_bihar_vistaar_network,
    initiate_bihar_scheme_status_check,
    check_bihar_scheme_status_with_otp,
)
from agents.tools.maha_vistaar import call_maha_vistaar_network
from agents.tools.pmkisan_scheme_status import (
    initiate_pm_kisan_status_check,
    check_pm_kisan_status_with_otp,
)
from agents.tools.pmfby_scheme_status import (
    initiate_pmfby_status_check,
    check_pmfby_status_with_otp,
)
from agents.tools.shc_scheme_status import check_shc_status
from agents.tools.pmkisan_grievance import (
    pmkisan_grievance_send_otp,
    pmkisan_submit_grievance,
    pmkisan_grievance_status,
)
from agents.tools.smam_scheme_status import check_smam_scheme_status
from agents.tools.pmfby_grievance import (
    initiate_pmfby_grievance_otp,
    check_pmfby_grievance_otp,
    pmfby_grievance_status,
    pmfby_submit_grievance,
)
from agents.tools.aif import (
    initiate_aif_otp,
    verify_aif_otp,
    check_aif_loan_status,
    check_aif_grievance_status,
)
from agents.tools.kcc import (
    initiate_kcc_otp,
    check_kcc_application_status,
    select_kcc_application,
)
from agents.tools.khc import (
    initiate_khc_otp,
    verify_khc_otp,
    lookup_khc_reference,
    find_khc_location,
    get_khc_grievance_options,
    check_khc_grievance_status,
    register_khc_grievance,
)
from agents.tools.terms import search_terms
from agents.tools.search import (
    search_documents,
    search_video,
    search_pests_diseases,
    search_schemes,
)
from agents.tools.advisory import search_advisory
from agents.tools.weather import weather_forecast
from agents.tools.imd_advisory import imd_agromet_advisory
from agents.tools.mandi import get_mandi_prices
from agents.tools.commodity import search_commodity
from agents.tools.maps import reverse_geocode, forward_geocode
from agents.tools.gfr import (
    gfr_get_crop_registries,
    gfr_get_recommendations,
)
from agents.tools.sathi_seed import (
    get_sathi_crop_groups,
    list_sathi_crops_in_group,
    search_sathi_seed_availability,
)
from agents.tools.npss import analyze_crop_image
from agents.tools.agristack import (
    get_agristack_farmer_location,
    get_agristack_farmer_crops,
    get_agristack_farmer_profile,
    only_with_agristack_consent,
)

async def _gemma_schema(ctx, tool_def):
    return replace(tool_def, parameters_json_schema=gemma_compatible(tool_def.parameters_json_schema))


# Voice calls only: bound to the feedback.collect skill, which only agents.voice enables.
from agents.tools.feedback import submit_feedback
# Assistant profile only: bound to the transaction.lookup skill, which only the assistant agent enables.
from agents.tools.mock_transaction import mock_transaction_lookup

TOOLS = [
    Tool(submit_feedback, takes_ctx=True, strict=False),
    Tool(mock_transaction_lookup, takes_ctx=True, strict=False),
    Tool(ffs_send_otp, takes_ctx=True, sequential=True, strict=False, prepare=_gemma_schema),
    Tool(ffs_verify_otp, takes_ctx=True, sequential=True, strict=False, prepare=_gemma_schema),
    Tool(ffs_get_entitlement, takes_ctx=True, sequential=True, strict=False, prepare=_gemma_schema),
    Tool(ffs_find_shops, takes_ctx=True, sequential=True, strict=False, prepare=_gemma_schema),
    Tool(ffs_create_booking, takes_ctx=True, sequential=True, strict=False, prepare=_gemma_schema),
    Tool(
        call_amul_vistaar_network,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        call_maha_vistaar_network,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        call_bihar_vistaar_network,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        initiate_bihar_scheme_status_check,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_bihar_scheme_status_with_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        initiate_pm_kisan_status_check, 
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_pm_kisan_status_with_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        initiate_pmfby_status_check,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_pmfby_status_with_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_shc_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        pmkisan_grievance_send_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_smam_scheme_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        pmkisan_submit_grievance,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        pmkisan_grievance_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        initiate_pmfby_grievance_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_pmfby_grievance_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        pmfby_grievance_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        pmfby_submit_grievance,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        initiate_aif_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        verify_aif_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_aif_loan_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_aif_grievance_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        initiate_kcc_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_kcc_application_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        select_kcc_application,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        check_khc_grievance_status,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        initiate_khc_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        verify_khc_otp,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        lookup_khc_reference,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        find_khc_location,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        get_khc_grievance_options,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        register_khc_grievance,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        search_terms,
        takes_ctx=False,
        strict=False,
    ),
    Tool(
        search_documents,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        search_schemes,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        search_advisory,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        search_video,
        takes_ctx=False,
        strict=False,
    ),
    Tool(
        search_pests_diseases,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        weather_forecast,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        get_mandi_prices,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        search_commodity,
        takes_ctx=False,
        strict=False,
    ),
    Tool(
        forward_geocode,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        reverse_geocode,
        takes_ctx=False,
        strict=False,
    ),
    Tool(
        gfr_get_crop_registries,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        gfr_get_recommendations,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        get_sathi_crop_groups,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        list_sathi_crops_in_group,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        search_sathi_seed_availability,
        takes_ctx=True,
        strict=False,
    ),
    Tool(
        analyze_crop_image,
        takes_ctx=True,
        strict=False,
    ),
    # Hidden from the model unless the farmer logged in with AgriStack and gave consent.
    Tool(
        get_agristack_farmer_location,
        takes_ctx=True,
        strict=False,
        prepare=only_with_agristack_consent,
    ),
    Tool(
        get_agristack_farmer_crops,
        takes_ctx=True,
        strict=False,
        prepare=only_with_agristack_consent,
    ),
    Tool(
        get_agristack_farmer_profile,
        takes_ctx=True,
        strict=False,
        prepare=only_with_agristack_consent,
    ),
    Tool(
        imd_agromet_advisory,
        takes_ctx=True,
        strict=False,
    ),
]
