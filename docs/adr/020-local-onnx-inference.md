# ADR-020 — Local ONNX inference for B13

Accepted for isolated evaluation under B13 approval. onnxruntime 1.32.0 and tokenizers 0.23.3 are already cached. They are optional infrastructure-only dependencies. No installation or network access is performed. The architecture matrix declares these two dependencies in infrastructure, preserving pure application/domain boundaries and the runtime prohibition on importing mlops.

ONNX runs CPUExecutionProvider with one intra/inter-op thread and a reused session. Tokenization uses the pinned local tokenizer.json and head-tail 512 tokens. Temperature scaling pairs with the pinned calibration split. The runtime inventory binds all consumed files, including the exported ONNX separately from upstream source weights. Runtime startup is unchanged. Output is EXPERIMENT_ONLY and does not authorize activation.

Deadline is checked on return from native inference. This adapter does not claim native execution cancellation. Process isolation is required for a hard execution deadline.

F0 abstains throughout the closed uncertainty interval. CORE passes the provisional rule level to Agent for context review. A model abstention supplies no proposed level. The final decision gate retains uncertainty while the classifier abstains.
