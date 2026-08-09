import { Composition, type CalculateMetadataFunction } from "remotion";
import { PourMoltenIron } from "./pour-molten-iron";
import { IndustrialAtlas30s } from "./industrial-atlas-30s";
import { OceanShot, type OceanShotProps } from "./ocean-shot";

const oceanDefaultProps: OceanShotProps = {
  shotId: 'SHOT_00',
  mode: 'infographic',
  voiceText: 'Ocean shot preview.',
  visualAction: 'Editorial ocean explainer.',
  hudGraphic: 'REMOTION COMPOSITION',
  targetDuration: 4,
};

const calculateOceanShotMetadata: CalculateMetadataFunction<OceanShotProps> = ({props}) => ({
  durationInFrames: Math.max(1, Math.round(props.targetDuration * 30)),
  props,
});

export const Root = () => (
  <>
    <Composition id="PourMoltenIron" component={PourMoltenIron} durationInFrames={76} fps={30} width={1920} height={1080} />
    <Composition id="IndustrialAtlas30s" component={IndustrialAtlas30s} durationInFrames={908} fps={30} width={1920} height={1080} />
    <Composition id="OceanShot" component={OceanShot} durationInFrames={120} fps={30} width={1920} height={1080} defaultProps={oceanDefaultProps} calculateMetadata={calculateOceanShotMetadata} />
  </>
);
