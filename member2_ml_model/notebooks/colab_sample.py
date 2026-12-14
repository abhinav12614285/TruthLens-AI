"""Member 2 sample run (also works in Colab after uploading the repo).

In Colab:
  %pip install -r requirements.txt
  !python member1_data_testing/scripts/prepare_data.py
  !python member2_ml_model/scripts/train_model.py
Then run this file or paste the body into a notebook cell.
"""

from member2_ml_model.src.ml.predict import predict

SAMPLES = [
    "SHOCKING: Secret documents reveal that microchip vaccines are a hoax invented to control the public.",
    "Health officials reported 40 new cases of seasonal influenza this week, according to a Monday briefing.",
]

if __name__ == "__main__":
    for sample in SAMPLES:
        print(sample[:80], "->", predict(sample))
