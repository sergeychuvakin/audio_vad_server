// This is a spec for streaming messages between services.
// It is not a spec for messages between client and gateway.
// For that, see `src/websocket/protocol.ts`.
// It's kept as a flat map intentionally for ease of use.
// Channel names are not prefixed with env or tenant id - this is intentional simplification.
// Channel names contain ingress/egress/internal prefixes for reference.
// Ingress comes from the gateway, egress goes to the gateway, and internal is for messages between services.
// Stateful services (and gateway) typically require a conversationId to be present in the channel name for messages to be consumed by the right instance.
// Audio is sent base64 encoded PCM 16000. This gives some overhead, but allows to have extra metadata in the message.
export const Channels = {
    // used to init VAD for each conversation
    InitVAD: {
      id: 'InitVAD',
      name: () => 'convai:ingress:vad:init' as const,
      schema: type({
        type: "'vad_init'",
        conversationId: 'string',
        channelName: 'string',
      }).and(BusMessageSchema),
    },
    // incoming user audio frames (~30ms each, depends on vad model)
    AudioFrameRaw: {
      id: 'AudioFrameRaw',
      name: (conversationId: string) => `convai:ingress:audio:raw-frame:${conversationId}` as const,
      schema: type({
        type: "'audio_raw_frame'",
        frameId: 'string',
        audioRawFrame: 'string', // PCM 16000 base64
      }).and(BusMessageSchema),
    },
    // vad score for a frame returned to the client for visualisation
    VadScore: {
      id: 'VadScore',
      name: () => 'convai:egress:vad-score' as const,
      schema: type({
        type: "'vad_score'",
        frameId: 'string',
        vadScore: 'number',
      }).and(BusMessageSchema),
    },
    // pruned audio phrase, assembled from frames during VAD on end of speech, ready to be parsed by STT service
    AudioFramePruned: {
      id: 'AudioFramePruned',
      name: () => 'convai:internal:audio:pruned-phrase' as const,
      schema: type({
        type: "'audio_pruned_phrase'",
        phraseId: 'string',
        audioPrunedPhrase: 'string', // PCM 16000 base64
      }).and(BusMessageSchema),
    },
    // user transcript, assembled by STT service to be sent to the client
    UserTranscriptClient: {
      id: 'UserTranscriptClient',
      name: (conversationId: string) => `convai:egress:user-transcript-client:${conversationId}` as const,
      schema: type({
        type: "'user_transcript'",
        phraseId: 'string',
        userTranscript: 'string',
      }).and(BusMessageSchema),
    },
    // user transcript, assembled by STT service to be sent to the agent
    UserTranscriptAgent: {
      id: 'UserTranscriptAgent',
      name: () => 'convai:internal:user-transcript-agent' as const,
      schema: type({
        type: "'user_transcript'",
        phraseId: 'string',
        userTranscript: 'string',
      }).and(BusMessageSchema),
    },
    // agent response, assembled by agent service based on user transcript and context
    AgentResponseClient: {
      id: 'AgentResponseClient',
      name: (conversationId: string) => `convai:egress:agent-response-client:${conversationId}` as const,
      schema: type({
        type: "'agent_response'",
        responseId: 'string',
        agentResponse: 'string',
      }).and(BusMessageSchema),
    },
    // agent response, assembled by agent service to be sent to TTS service
    AgentResponseForTTS: {
      id: 'AgentResponseForTTS',
      name: () => 'convai:internal:agent-response-for-tts' as const,
      schema: type({
        type: "'agent_response'",
        responseId: 'string',
        agentResponse: 'string',
      }).and(BusMessageSchema),
    },
    // audio response, assembled by TTS service from agent response
    AudioResponseClient: {
      id: 'AudioResponseClient',
      name: (conversationId: string) => `convai:egress:audio-response-client:${conversationId}` as const,
      schema: type({
        type: "'audio'",
        responseId: 'string',
        audioResponse: 'string', // PCM 16000 base64
      }).and(BusMessageSchema),
    },
    // TODO:
    // context update
    // text user message
    // interuptions
    // tool calls
  } as const;