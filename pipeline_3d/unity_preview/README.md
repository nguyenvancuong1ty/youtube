# Unity semantic preview

This is a minimal Unity 2022.3 LTS preview project for the first three
`ocean_friend_vi` semantic Scene DSL v2 shots.

1. Open this directory in Unity 2022.3 or newer.
2. Let the editor import the project. The editor bootstrap creates and opens
   `Assets/Scenes/OceanFriendPreview.unity` automatically.
3. Press Play. Use the `Shot` field on `SemanticPreviewBehaviour` to switch
   between `shot_001`, `shot_002`, and `shot_003`.

The preview uses primitive Unity geometry to prove that semantic intents are
portable. Production assets can replace the primitive factories without
changing the Scene DSL.
