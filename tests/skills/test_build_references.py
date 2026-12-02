"""Static checks on skills/build/references (no Claude run needed)."""

import pytest

from conftest import REPO


LTR_FIELD_APIS = {
    "flutter": "TextDirection.ltr",
    "android-compose": "TextDirection.Ltr",
    "kmp-cmp": "TextDirection.Ltr",
    "ios-swiftui": "\\.layoutDirection, .leftToRight",
    "react-native": "I18nManager.isRTL",
    "web-react": 'dir="ltr"',
    "web-vue": 'dir="ltr"',
    "web-svelte": 'dir="ltr"',
    "web-html": 'dir="ltr"',
}


@pytest.mark.parametrize("platform,api", LTR_FIELD_APIS.items())
def test_build_reference_keeps_ltr_values_ltr_in_rtl(platform, api):
    text = (REPO / "skills/build/references" / f"{platform}.md").read_text()
    assert "always written left to right (email, URL, phone number, password, codes)" in text
    assert api in text, api


def test_web_vue_build_reference_has_no_json_comment_todo():
    text = (REPO / "skills/build/references/web-vue.md").read_text()
    assert '" // TODO' not in text
    assert "JSON catalogs can't hold comments" in text


@pytest.mark.parametrize("platform,ext", [("web-react", "*.stories.tsx"), ("web-vue", "*.stories.ts"),
                                          ("web-svelte", "*.stories.ts")])
def test_web_build_references_specify_csf3_storybook(platform, ext):
    text = (REPO / "skills/build/references" / f"{platform}.md").read_text()
    assert ext in text
    assert "CSF3" in text and "StoryObj" in text
    assert "never install storybook" in text.lower()


def test_web_capture_includes_rendered_dom_a11y_checks():
    text = (REPO / "skills/verify/references/web-capture.md").read_text()
    for needle in ("missing_names", "low_contrast", "focus_not_visible", "a11y"):
        assert needle in text, needle
