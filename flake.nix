{
  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixpkgs-unstable";
    flake-utils = {
      url = "github:numtide/flake-utils";
    };
  };

  outputs =
    {
      self,
      nixpkgs,
      flake-utils,
      ...
    }@inputs:
    flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = import nixpkgs {
          inherit system;
        };
        myPython = (
          pkgs.python311.withPackages (
            ps: with ps; [
              openai-whisper
              pyaudio
              python-dotenv
              requests
              pyttsx3
            ]
          )
        );
        dependencies = [
          myPython
          pkgs.alsa-plugins
          pkgs.pulseaudio
        ];
      in
      rec {
        defaultApp = apps.voice-detection;

        apps.voice-detection = {
          type = "app";
          program = "${defaultPackage}/bin/voice-detection";
        };

        devShells.default = pkgs.mkShell {
          buildInputs = [ dependencies ];
        };

        defaultPackage = pkgs.stdenv.mkDerivation {
          name = "voice-detection";
          buildInputs = dependencies;
          src = ./.;
          dontBuild = true;
          installPhase = ''
                        mkdir -p $out/bin
                        mkdir -p $out/lib
                        # Copy the entire src directory
                        cp -r src $out/lib/
                        # Copy other necessary files
                        cp -r config $out/lib/ 2>/dev/null || true
                        # Create the voice-detection script
                        # Set ALSA_PLUGIN_DIR and LD_LIBRARY_PATH so ALSA can find the PulseAudio plugins
                        cat > $out/bin/voice-detection <<EOF
            #!${pkgs.stdenv.shell}
            export ALSA_PLUGIN_DIR="${pkgs.alsa-plugins}/lib/alsa-lib"
            export LD_LIBRARY_PATH="${pkgs.alsa-plugins}/lib:${pkgs.pulseaudio}/lib:\''${LD_LIBRARY_PATH:-}"
            export PYTHONPATH="$out/lib:\''${PYTHONPATH:-}"
            ${myPython}/bin/python3 -m src.main "\$@"
            EOF
                        chmod +x $out/bin/voice-detection
          '';
        };
      }
    );
}
