from agent_lab.services.stream_context import bind_stream_id, current_stream_id


class TestStreamContext:
    def test_default_stream_id_is_none(self):
        assert current_stream_id() is None

    def test_bind_sets_and_restores_stream_id(self):
        with bind_stream_id("stream-1"):
            assert current_stream_id() == "stream-1"
        assert current_stream_id() is None

    def test_nested_bind_restores_outer_stream_id(self):
        with bind_stream_id("outer"):
            with bind_stream_id("inner"):
                assert current_stream_id() == "inner"
            assert current_stream_id() == "outer"
        assert current_stream_id() is None

    def test_bind_restores_after_exception(self):
        try:
            with bind_stream_id("stream-1"):
                raise RuntimeError("boom")
        except RuntimeError:
            pass
        assert current_stream_id() is None
