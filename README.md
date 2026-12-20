# LLMs GPU VRAM Requirements Calculator

Estimate memory for 61 model-size presets from 6B to 397B at 4, 8, and 16 bits.

## Windows app

Download [LLMs_GPU_VRAM_Calculator.exe](https://github.com/Gabrieliam42/LLMs_GPU_VRAM_Calculator/releases/download/1.0.0/LLMs_GPU_VRAM_Calculator.exe) and open it.

1. Enter your **Available GPU VRAM (GiB)**.
2. Enter the system RAM you can dedicate to the model in **Available RAM Offload (GiB)**. Leave it blank or enter `0` for a GPU-only estimate.
3. Select **Check Models**. The table shows a value only when that precision fits your combined VRAM and RAM budget. When an estimate uses RAM, parentheses show your entered VRAM and the additional RAM needed.

A dash (`--`) means that precision exceeds your budget. All model sizes stay in the table by default. Select **Hide sizes with no fits** to hide rows containing only dashes.

![Calculator showing the VRAM and RAM split for a 20B model](docs/calculator-vram-ram-split.png)

With 12 GiB VRAM and 32 GiB RAM available, the 20B row at 16-bit shows `42.84 (12VRAM+30.84RAM)`.

### Example with 72 GiB VRAM and 128 GiB RAM

The combined budget is 200 GiB. A 320B model at 4-bit estimates 171.36 GiB total, including 99.36 GiB in system RAM. A 397B model at 4-bit estimates 212.60 GiB, so its cell shows a dash.

| Model size | 4-bit (GiB) | 8-bit (GiB) | 16-bit (GiB) |
| --- | ---: | ---: | ---: |
| 125B | 66.94 | 133.88 (72VRAM+61.88RAM) | -- |
| 320B | 171.36 (72VRAM+99.36RAM) | -- | -- |
| 397B | -- | -- | -- |

## Run from source

From the project folder, run `python .\LLMs_GPU_VRAM_Calculator.py` to open the GUI. Tkinter must be available in the Python environment.

Run `python .\LLMs_GPU_VRAM_Calculator-CLI.py` to print the full estimate table without budget filtering. The CLI requires pandas, listed in `requirements.txt`.

## How the estimate works

The calculator multiplies the total parameter count by bits per parameter and divides by eight. It converts the result to GiB (1 GiB = 1,073,741,824 bytes), rounds to two decimals, and adds 15% overhead. These are uniform bit-width estimates. Actual memory depends on quantization, context and KV cache, runtime buffers, and which weights the backend can place in RAM. [llama.cpp offload settings](https://github.com/ggml-org/llama.cpp/blob/master/tools/cli/README.md)

## Model counts

- Published sizes include 36B for Hermes 4.3, 60B for the Comet GGUF, 118B for Laguna S, 123B for Devstral 2, 284B for the DeepSeek V4 Flash GGUF, 320B for GLM-5.3-Flash, and 397B for Ornith. [Hermes](https://huggingface.co/NousResearch/Hermes-4.3-36B) [Comet GGUF](https://huggingface.co/Felladrin/gguf-Q8_0-Comet-60B-A12B) [Laguna](https://huggingface.co/poolside/Laguna-S-2.1) [Devstral](https://huggingface.co/mistralai/Devstral-2-123B-Instruct-2512) [DeepSeek GGUF](https://huggingface.co/unsloth/DeepSeek-V4-Flash-0731-GGUF) [GLM](https://huggingface.co/zai-org/GLM-5.3-Flash) [Ornith](https://huggingface.co/ornith-ai/Ornith-1.5-397B)
- The published counts for Inkling 2 Mini and the two gpt-oss models are 26.4B, 20.91B, and 116.83B. [Inkling model card](https://huggingface.co/thinkingmachines/Inkling-2-Mini#parameters) [gpt-oss architecture](https://deploymentsafety.openai.com/gpt-oss/architecture)
- Qwen4 35B and Qwen3.8 Flash-Next 125B have about 57B and 180B language-model parameters when including n-gram embeddings and MTP. The listed GGUF repositories report 56B and 177B. [Qwen4 model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) [Qwen4 GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) [Flash-Next model card](https://huggingface.co/Qwen/Qwen3.8-Flash-Next) [Flash-Next GGUF](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF)

**Script Developer:** Gabriel Mihai Sandu

**GitHub Profile:** [Gabrieliam42](https://github.com/Gabrieliam42)
