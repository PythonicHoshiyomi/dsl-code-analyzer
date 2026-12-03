# Each rule checks one field exposed by the Python source analyzer.
rule has_function: function_count >= 1 -> "Define at least one function"
rule has_main_guard: has_main_guard == true -> "Include a __main__ entry point"
rule no_imports_required: import_count == 0 -> "Keep this example self-contained"