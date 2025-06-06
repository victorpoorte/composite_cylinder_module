## Examples
The examples are structured in the same way as the directories are organised, thus targeting the specific models (strain_computers, buckling, etc).

Examples may include recreations of literature, where the name of the folder denotes the indicated paper. Other exmaples are verification plots of the model, or just plain exmaples of how the models can be used.

## Running an Example
Run a specific configuration:

```
python -m examples.<path to example>.main config.yaml --save --format png
```

Or run all configurations in the example folder:

```
python -m examples.<path to example>.main --save
```
