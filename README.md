# manymusic-mtg-jamendo-stim-scripts

This repository contains the scripts used to create the [ManyMusic-stim](https://github.com/manymusic/stim) dataset.

## Install

1. Clone this repo:  `git clone https://github.com/manymusic/manymusic-mtg-jamendo-stim-scripts.git`

2. Get [mtg-jamendo-dataset](https://github.com/MTG/mtg-jamendo-dataset) as a submodule:  `git submodule init && git submodule update`

3. Create a virtual env:  `python3 -m venv venv`
4. Activate a virtual env:
   - Mac/Linux: `source venv/bin/activate`
   - Windows: `source venv/Scripts/activate`

5. Install the Python dependencies:  `pip install -r requirements.txt`

> [!NOTE]  
> An additional requirements file `requirements-dev.txt` should be used to run other functionalities apart from the Streamlit annotation app.

## Jamendo-A: Generation of the ManyMusic song pre-selection (not needed for annotation)

1. Copy the data into `data/`.
The required files are: `mtg-jamendo-predictions-algos.pk`, `mtg-jamendo-predictions-av.pk`, `mtg-jamendo-predictions.tsv`, and the timewise `predictions/`.

2. Generate the preselection filist with the following script: `./generate_jamendo_a.sh`

Internally, this script runs the following steps:

1. `manymusic-algoritmic-filtering.py` generates a list of files that pass the algorithmic filtering criteria.
This functionality was implemented as a Streamlit app to facilitate the exploration of the filtering parameters.
2. `sampling.py` samples a given number of tracks from genre-specific k-means clusters created on A/V trajectory features.

3. `postprocess.py` generates a tsv file combining results from several sampling runs. In our experiments we combined clusters from normalized and unnormalized A/V features.

## Jamendo-B: Annotation of the ManyMusic song pre-selection

1. Go to the cloned directory and activate the virtual environment (VENV):
   - Mac/Linux: `source venv/bin/activate`
   - Windows: `source venv/Scripts/activate`
2. Run the script: `streamlit run manymusic-annotator.py`

## Additional scripts

The folder `streamlit_aux_apps/` contains auxiliary Streamlit apps that were used during the annotation process for quality control and data exploration.
