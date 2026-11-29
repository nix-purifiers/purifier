# SPDX-License-Identifier: MIT
#
# The functions of the `purifier` library namespace. README.md describes
# each of them.
{ lib }:
{
  lockedProjectInputs = import ./locked-project-inputs.nix { inherit lib; };
  projectInputsTool = ../../tools;
  testFixtures.nativePythonComposition = ../../tests/python/native_composition.py;
  testFixtures.jsonConsumer = ../../tests/json-consumer.nix;
  rubygemsCodecCompatibility = ../../tools/rubygems_codec.rb;
  rubygemsProjections = import ./rubygems-projections.nix { inherit lib; };
  rubygems0811ConsumerSdk = import ./rubygems-0811-consumer-sdk.nix { inherit lib; };
  rubygemsConsumerSdk = import ./rubygems-consumer-sdk.nix { inherit lib; };
  npmProjections = import ./npm-projections.nix { inherit lib; };
  npmRepositoryTool = ../../tools/npm_repository.py;
  npmCaptureTool = ../../tools/npm_capture.cjs;
  npmInstallRepository = import ./npm-install-repository.nix { inherit lib; };
  npmInputSelection = import ./npm-input-selection.nix { inherit lib; };
  pythonProjections = import ./python-projections.nix { inherit lib; };
  pythonRepositoryTool = ../../tools/python_repository.py;
  jvmProjections = import ./jvm-projections.nix { inherit lib; };
  webjarProjections = import ./webjar-projections.nix { inherit lib; };
  nativeProjections = import ./native-projections.nix { inherit lib; };
  condaNativeProjections = import ./conda-native-projections.nix { inherit lib; };
  nativeTargetProjections = import ./native-target-projections.nix { inherit lib; };
  wasmProjections = import ./wasm-projections.nix { inherit lib; };
  resourceProjections = import ./resource-projections.nix { inherit lib; };
  dataProjections = import ./data-projections.nix { inherit lib; };
  coursierInputsTool = ../../tools;
  clojureRewriteTool = ../../tools/rewrite_clojure.clj;
  jvmRepositoryTool = ../../tools/jvm_repository.py;
  sourceInput = import ./source-input.nix { inherit lib; };
  otpProjections = import ./otp-projections.nix { inherit lib; };
  sourceInputFromCapture = import ./source-input-from-capture.nix { inherit lib; };
  sourceInputTools = ../../pkgs/source-input;
  implementation = import ./implementation.nix { inherit lib; };
  implementationSource = import ./implementation-source.nix;
  inputIdentity = import ./input-identity.nix { inherit lib; };
  jvmSdkIdentity = import ./jvm-sdk-identity.nix { inherit lib; };
  jvmSdkAdapter = import ./jvm-sdk-adapter.nix { inherit lib; };
  jvmSdkResolve = import ./jvm-sdk-resolve.nix { inherit lib; };
  jvmSdkSourcesTool = ../../tools/jvm_sdk_sources.py;
  projectInputs = import ./project-inputs.nix { inherit lib; };
  fetchEntry = import ./fetch.nix { inherit lib; };
  replayServer = import ./replay-server.nix { inherit lib; };
  httpRecordsTool = ../../tools/http_records.py;
  tree = import ./tree.nix { inherit lib; };
  manifest = import ./manifest.nix { inherit lib; };
  inherit (import ./lock.nix { inherit lib; }) checkLock entriesFor;
  admits = import ./admits.nix { inherit lib; };
  wheels = import ./wheels.nix;
  wheelName = args: import ./wheel-name.nix ({ inherit lib; } // args);
}
