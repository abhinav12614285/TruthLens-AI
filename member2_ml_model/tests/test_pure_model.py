from member2_ml_model.src.ml.pure_model import PureTfidfLogReg


def test_style_model_separates_sensational_from_measured():
    fake = [
        "SHOCKING secret leak: they do not want you to know this hoax. Share before they delete it.",
        "Miracle exclusive: banned trick destroys everything overnight. Forward this now.",
        "Urgent whistleblower: tracking device in the secret plot. Media will stay silent.",
    ]
    real = [
        "Health officials reported new influenza cases according to a Monday briefing.",
        "Researchers published observational results and called for a randomised trial.",
        "City administrators said the metro project begins after an environmental review.",
    ]
    model = PureTfidfLogReg(min_df=1, max_features=400)
    model.fit(fake * 8 + real * 8, [1] * 24 + [0] * 24)
    assert model.fake_probability(fake[0]) > model.fake_probability(real[0])
