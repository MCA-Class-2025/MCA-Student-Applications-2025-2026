"""
=============================================================================
Module: src/execute_notebook.py
Project: NoticeSenseAI
Description: Executes every cell in notebooks/fusion_eda.ipynb and writes
             the real execution outputs (tables, print text, and base64 plots)
             into the notebook JSON so it is 100% pre-rendered.
=============================================================================
"""

import os
import sys
import io
import contextlib
import base64
import nbformat as nbf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def execute_and_populate_notebook():
    nb_path = os.path.join("notebooks", "fusion_eda.ipynb")
    if not os.path.exists(nb_path):
        raise FileNotFoundError(f"Notebook not found at {nb_path}")

    with open(nb_path, "r", encoding="utf-8") as f:
        nb = nbf.read(f, as_version=4)

    def notebook_display(obj):
        if hasattr(obj, "to_string"):
            print(obj.to_string())
        else:
            print(obj)

    # Execution namespace
    exec_globals = {
        "__name__": "__main__",
        "__file__": "fusion_eda.ipynb",
        "display": notebook_display
    }

    # Switch working directory to notebooks/ temporarily during execution so relative paths work
    orig_cwd = os.getcwd()
    os.chdir(os.path.dirname(os.path.abspath(nb_path)))

    try:
        execution_count = 1
        failures = []
        for cell in nb.cells:
            if cell.cell_type == "code":
                source = cell.source
                stdout_buf = io.StringIO()
                outputs = []

                # Clear existing plots
                plt.close("all")

                try:
                    with contextlib.redirect_stdout(stdout_buf):
                        exec(source, exec_globals)
                    
                    stdout_text = stdout_buf.getvalue()
                    if stdout_text:
                        outputs.append(nbf.v4.new_output(
                            output_type="stream",
                            name="stdout",
                            text=stdout_text
                        ))

                    # Check for generated matplotlib figures
                    figs = [plt.figure(n) for n in plt.get_fignums()]
                    for fig in figs:
                        img_buf = io.BytesIO()
                        fig.savefig(img_buf, format="png", dpi=150, bbox_inches="tight")
                        img_buf.seek(0)
                        b64_data = base64.b64encode(img_buf.getvalue()).decode("utf-8")
                        outputs.append(nbf.v4.new_output(
                            output_type="display_data",
                            data={"image/png": b64_data, "text/plain": "<Figure size ...>"},
                            metadata={}
                        ))
                    plt.close("all")

                except Exception as err:
                    failures.append(execution_count)
                    outputs.append(nbf.v4.new_output(
                        output_type="error",
                        ename=type(err).__name__,
                        evalue=str(err),
                        traceback=[str(err)]
                    ))
                    print(f"[Error in Cell {execution_count}]: {err}")

                cell.outputs = outputs
                cell.execution_count = execution_count
                execution_count += 1

    finally:
        os.chdir(orig_cwd)

    with open(nb_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    if failures:
        raise RuntimeError(f"Notebook cells failed: {failures}")
    print(f"[Success] Fully executed and saved '{nb_path}' with {execution_count-1} executed code cells and embedded plots.")


if __name__ == "__main__":
    execute_and_populate_notebook()
