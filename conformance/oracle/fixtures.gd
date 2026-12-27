extends "res://oracle.gd"

const TRIANGLE: PackedVector3Array = [Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0)]
const OUTLINE: PackedVector2Array = [Vector2(0, 0), Vector2(8, 0), Vector2(8, 8), Vector2(0, 8)]
const TEXT := "one two\nthree\n\tfour five\nsix"

var made: Array[Object] = []
var strays: Array[Node] = []
var rids: Array = []


func create_target(text: String) -> Object:
	if text.is_empty():
		return null
	if text.begins_with("@"):
		return Engine.get_singleton(text.substr(1))
	if text.begins_with("ready "):
		return ready(text.trim_prefix("ready "), true)
	var parts := text.split("/")
	var target := create(parts[0])
	if parts.size() == 2:
		var child: Node = create(parts[1])
		child.name = "Child"
		target.add_child(child)
	return target


func create(type: String) -> Object:
	var object: Object = ClassDB.instantiate(type)
	if object != null:
		made.append(object)
	return object


func close_actions() -> void:
	var count := log.messages.size()
	for object: Variant in made:
		if is_instance_valid(object) and object is UndoRedo:
			object.commit_action()
	log.messages.resize(count)


func release() -> void:
	close_actions()
	for object: Variant in made:
		if is_instance_valid(object) and not object is RefCounted:
			object.free()
	made.clear()
	for node: Variant in strays:
		if is_instance_valid(node) and node.get_parent() == null and node != root:
			node.free()
	strays.clear()
	kept.clear()
	rids.reverse()
	var joints := rids.filter(func(pair: Array) -> bool: return pair.back() is String and pair.back() == "joint_create")
	for pair: Array in joints + rids.filter(func(pair: Array) -> bool: return pair not in joints):
		pair[0].free_rid(pair[1])
	rids.clear()


func argument(text: String, target: Object) -> Variant:
	if text == "@child":
		return target.get_child(0)
	if text.begins_with("@new "):
		return create(text.trim_prefix("@new "))
	if text.begins_with("@ready "):
		return ready(text.trim_prefix("@ready "), false)
	if text.begins_with("@rid "):
		return make_rid(target, text.trim_prefix("@rid "))
	if text.begins_with("@array "):
		var names := text.split(" ")
		return Array([ready(names[2], false)], TYPE_OBJECT, names[1], null)
	return parse(text, target)


func make_rid(server: Object, maker: String) -> RID:
	if maker.ends_with("_joint"):
		return make_joint(server, maker.trim_suffix("_joint"))
	if maker == "spaced_body":
		var body := make_rid(server, "body_create")
		server.body_set_space(body, shared_space(server))
		return body
	var rid: RID = server.call(maker)
	rids.append([server, rid, maker])
	if maker == "create_font":
		server.font_set_data(rid, font_data())
	elif maker == "create_shaped_text":
		var font := make_rid(server, "create_font")
		server.shaped_text_add_string(rid, "one two", [font], 16)
	elif maker == "rectangle_shape_create":
		server.shape_set_data(rid, Vector2(4, 4))
	elif maker == "box_shape_create":
		server.shape_set_data(rid, Vector3(4, 4, 4))
	elif maker in ["body_create", "area_create"]:
		var shape_maker := "rectangle_shape_create" if server is PhysicsServer2D else "box_shape_create"
		server.call(maker.replace("create", "add_shape"), rid, make_rid(server, shape_maker))
	elif maker == "multimesh_create":
		server.multimesh_allocate_data(rid, 3, RenderingServer.MULTIMESH_TRANSFORM_3D)
	elif maker == "skeleton_create":
		server.skeleton_allocate_data(rid, 3)
	return rid


func shared_space(server: Object) -> RID:
	for pair: Array in rids:
		if pair[2] == "space":
			return pair[1]
	var space: RID = server.space_create()
	rids.append([server, space, "space"])
	return space


func make_joint(server: Object, kind: String) -> RID:
	var bodies: Array[RID] = [make_rid(server, "spaced_body"), make_rid(server, "spaced_body")]
	var joint := make_rid(server, "joint_create")
	if server is PhysicsServer2D:
		if kind == "pin":
			server.joint_make_pin(joint, Vector2(1, 2), bodies[0], bodies[1])
		else:
			server.joint_make_damped_spring(joint, Vector2(1, 2), Vector2(5, 6), bodies[0], bodies[1])
	elif kind == "pin":
		server.joint_make_pin(joint, bodies[0], Vector3(1, 2, 3), bodies[1], Vector3(4, 5, 6))
	else:
		server.call("joint_make_" + kind, joint, bodies[0], Transform3D.IDENTITY, bodies[1], Transform3D.IDENTITY)
	return joint


func font_data() -> PackedByteArray:
	var font := ThemeDB.fallback_font
	while font is FontVariation:
		font = font.base_font
	return font.data if font is FontFile else PackedByteArray()


func ready(type: String, in_tree: bool) -> Object:
	var object := produce(type)
	if object == null:
		return null
	if in_tree and object is Node and object.get_parent() == null:
		if object is SkeletonModifier3D or object is PhysicalBone3D or object is BoneAttachment3D:
			ready("Skeleton3D", true).add_child(object)
		else:
			root.add_child(object)
	prepare(object)
	return object


func produce(type: String) -> Object:
	match type:
		"TreeItem":
			return ready("Tree", true).get_root().get_first_child()
		"TextServer":
			return TextServerManager.get_primary_interface()
		"SceneTreeTimer":
			return create_timer(5)
		"Tween":
			return ready("Node", true).create_tween()
		"PropertyTweener":
			var tween: Tween = ready("Tween", true)
			return tween.tween_property(made[0], "process_priority", 5, 1.0)
		"IntervalTweener":
			return ready("Tween", true).tween_interval(1.0)
		"CallbackTweener":
			var tween: Tween = ready("Tween", true)
			return tween.tween_callback(made[0].get_class)
		"MethodTweener":
			var tween: Tween = ready("Tween", true)
			return tween.tween_method(made[0].set_process_priority, 1, 5, 1.0)
		"SceneState":
			return ready("PackedScene", false).get_state()
		"SkinReference":
			return ready("Skeleton3D", true).register_skin(ready("Skin", false))
		"RegExMatch":
			return RegEx.create_from_string("(?<a>b)c").search("abcd")
		"PhysicsDirectBodyState2D", "PhysicsDirectBodyState3D":
			var server: Object = PhysicsServer2D if type.ends_with("2D") else PhysicsServer3D
			var space := make_rid(server, "space_create")
			server.space_set_active(space, true)
			var body := make_rid(server, "body_create")
			server.body_set_space(body, space)
			return server.body_get_direct_state(body)
		"PhysicsDirectSpaceState2D", "PhysicsDirectSpaceState3D":
			var server: Object = PhysicsServer2D if type.ends_with("2D") else PhysicsServer3D
			var space := make_rid(server, "space_create")
			server.space_set_active(space, true)
			return server.space_get_direct_state(space)
		"AudioStreamGeneratorPlayback", "AudioStreamPlaybackInteractive", "AudioStreamPlaybackPlaylist", "AudioStreamPlaybackPolyphonic", "AudioStreamPlaybackSynchronized":
			var streams := {
				"AudioStreamGeneratorPlayback": "AudioStreamGenerator",
				"AudioStreamPlaybackInteractive": "AudioStreamInteractive",
				"AudioStreamPlaybackPlaylist": "AudioStreamPlaylist",
				"AudioStreamPlaybackPolyphonic": "AudioStreamPolyphonic",
				"AudioStreamPlaybackSynchronized": "AudioStreamSynchronized",
			}
			return ready(streams[type], false).instantiate_playback()
		"TileData":
			var tiles: TileSet = ready("TileSet", false)
			var data: TileData = tiles.get_source(0).get_tile_data(Vector2i.ZERO, 0)
			prepare_tile(data)
			return data
	return create(type) if ClassDB.can_instantiate(type) else null


func prepare(object: Object) -> void:
	if object is Node:
		prepare_node(object)
	else:
		prepare_data(object)
		prepare_shape(object)


func prepare_node(node: Node) -> void:
	if node is Control:
		prepare_control(node)
	elif node is Node3D:
		prepare_node_3d(node)
	elif node is PopupMenu:
		for label: String in ["a", "b", "c"]:
			node.add_item(label)
	elif node is AnimationMixer:
		node.add_animation_library("", ready("AnimationLibrary", false))
		if node is AnimationPlayer:
			node.play("a")
		if node is AnimationTree:
			node.tree_root = ready("AnimationNodeStateMachine", false)
	elif node is Line2D or node is Polygon2D or node is CollisionPolygon2D or node is NavigationObstacle2D:
		node.set("points" if node is Line2D else "vertices" if node is NavigationObstacle2D else "polygon", OUTLINE)
		if node is Polygon2D:
			node.add_bone(^"a", [1, 0, 0, 0])
	elif node is TileMap or node is TileMapLayer:
		node.tile_set = ready("TileSet", false)
		if node is TileMap:
			node.set_cell(0, Vector2i.ZERO, 0, Vector2i.ZERO)
		else:
			node.set_cell(Vector2i.ZERO, 0, Vector2i.ZERO)
	elif node is CollisionObject2D:
		node.shape_owner_add_shape(node.create_shape_owner(node), ready("RectangleShape2D", false))
	elif node is AnimatedSprite2D:
		node.sprite_frames = ready("SpriteFrames", false)
		node.animation = "a"
	elif node is Sprite2D:
		node.hframes = 4
		node.vframes = 4
	elif node is FileDialog:
		for label: String in ["a", "b", "c"]:
			node.add_option(label, ["a", "b", "c"], 0)
	elif node is Skeleton2D:
		for label: String in ["a", "b", "c"]:
			var bone := Bone2D.new()
			bone.name = label
			node.add_child(bone)
		node.set_modification_stack(ready("SkeletonModificationStack2D", false))
	if node.get_child_count() == 0 and not node is Window:
		var child: Node = Control.new() if node is Control else Node3D.new() if node is Node3D else Node2D.new()
		child.name = "Child"
		node.add_child(child)


func prepare_control(node: Control) -> void:
	node.size = Vector2(200, 100)
	if node is TextEdit:
		node.text = TEXT
		for i in 3:
			node.add_gutter()
		if node is CodeEdit:
			node.line_folding = true
	elif node is LineEdit:
		node.text = "one two"
	elif node is Label:
		node.text = TEXT
	elif node is RichTextLabel:
		node.add_text(TEXT)
		node.push_table(2)
		node.push_cell()
	elif node is ItemList or node is OptionButton:
		for label: String in ["a", "b", "c"]:
			node.add_item(label)
	elif node is TabBar:
		for label: String in ["a", "b", "c"]:
			node.add_tab(label)
	elif node is TabContainer or node is GraphNode:
		for label: String in ["a", "b", "c"]:
			var part := Control.new()
			part.name = label
			node.add_child(part)
		if node is GraphNode:
			node.set_slot(0, true, 0, Color.RED, true, 0, Color.BLUE)
			node.set_slot(1, true, 1, Color.RED, true, 1, Color.BLUE)
	elif node is GraphEdit:
		for label: String in ["a", "b"]:
			var part := GraphNode.new()
			part.name = label
			var inner := Control.new()
			inner.name = "Child"
			part.add_child(inner)
			part.set_slot(0, true, 0, Color.RED, true, 0, Color.BLUE)
			node.add_child(part)
	elif node is MenuBar:
		for label: String in ["a", "b", "c"]:
			var menu := PopupMenu.new()
			menu.name = label
			node.add_child(menu)
	elif node is Tree:
		node.columns = 4
		var top: TreeItem = node.create_item()
		for label: String in ["a", "b", "c"]:
			var item: TreeItem = node.create_item(top)
			item.set_text(0, label)
			item.add_button(0, ready("ImageTexture", false))
			node.create_item(item)


func prepare_node_3d(node: Node3D) -> void:
	if node is Skeleton3D:
		for label: String in ["a", "b", "c"]:
			node.add_bone(label)
		node.set_bone_parent(1, 0)
		node.set_bone_parent(2, 1)
	elif node is MeshInstance3D:
		node.mesh = ready("ArrayMesh", false)
	elif node is MultiMeshInstance3D:
		node.multimesh = ready("MultiMesh", false)
	elif node is CollisionObject3D and not node is PhysicalBone3D:
		node.shape_owner_add_shape(node.create_shape_owner(node), ready("BoxShape3D", false))
	elif node is GridMap:
		node.mesh_library = ready("MeshLibrary", false)
		node.set_cell_item(Vector3i.ZERO, 0)
	elif node is AnimatedSprite3D:
		node.sprite_frames = ready("SpriteFrames", false)
		node.animation = "a"
	elif node is Sprite3D:
		node.hframes = 4
		node.vframes = 4
	elif node is SkeletonModifier3D:
		prepare_modifier(node)
	elif node is Path3D:
		node.curve = ready("Curve3D", false)


func prepare_modifier(node: SkeletonModifier3D) -> void:
	for setter: String in ["set_setting_count", "set_chain_count"]:
		if node.has_method(setter):
			node.call(setter, 3)
	if node.has_method("set_root_bone") and node.has_method("set_end_bone"):
		for i in 3:
			node.call("set_root_bone", i, 0)
			node.call("set_end_bone", i, 2)
	if node is SpringBoneSimulator3D:
		for i in 3:
			node.set_enable_all_child_collisions(i, false)
			node.set_collision_count(i, 3)


func prepare_data(object: Object) -> void:
	if object is Image:
		object.set_data(4, 4, false, Image.FORMAT_RGBA8, PackedByteArray(range(64)))
	elif object is ImageTexture:
		object.set_image(ready("Image", false))
	elif object is AnimationLibrary:
		object.add_animation("a", ready("Animation", false))
	elif object is Animation:
		prepare_animation(object)
	elif object is Curve:
		for i in 3:
			object.add_point(Vector2(i * 0.5, i * 0.25))
	elif object is Curve2D:
		for i in 3:
			object.add_point(Vector2(i * 4, i * i))
	elif object is Curve3D:
		for i in 3:
			object.add_point(Vector3(i * 4, i * i, 0))
	elif object is SpriteFrames:
		object.add_animation("a")
		for i in 3:
			object.add_frame("a", ready("ImageTexture", false))
	elif object is AStar2D or object is AStar3D:
		for i in 4:
			object.add_point(i, Vector2(i, i * i) if object is AStar2D else Vector3(i, i * i, 0))
		object.connect_points(0, 1)
		object.connect_points(1, 2)
	elif object is AStarGrid2D:
		object.region = Rect2i(0, 0, 8, 8)
		object.update()
	elif object is Theme:
		object.set_color("a", "a", Color.RED)
		object.set_constant("a", "a", 5)
		object.set_font("a", "a", ready("FontVariation", false))
		object.set_font_size("a", "a", 5)
		object.set_icon("a", "a", ready("ImageTexture", false))
		object.set_stylebox("a", "a", ready("StyleBoxFlat", false))
	elif object is BitMap:
		object.create(Vector2i(4, 4))
		object.set_bit(1, 2, true)
	elif object is ConfigFile:
		object.set_value("a", "a", 5)
	elif object is FontFile:
		object.data = font_data()
	elif object is FontVariation:
		object.base_font = ThemeDB.fallback_font
	elif object is TextLine or object is TextParagraph:
		object.add_string("one two", ThemeDB.fallback_font, 16)
	elif object is Translation or object is TranslationDomain:
		if object is TranslationDomain:
			object.add_translation(ready("Translation", false))
		elif not object is OptimizedTranslation:
			object.add_message("a", "b")
	elif object is UndoRedo:
		object.create_action("a")
		object.add_do_method(get_class)
		object.add_undo_method(get_class)
		object.commit_action()
		object.create_action("b")
	elif object is PackedScene:
		object.pack(ready("Skeleton2D", false))
	elif object is StreamPeerBuffer:
		object.data_array = PackedByteArray(range(64))
	elif object is RegEx:
		object.compile("(?<a>b)?c")
	elif object is Expression:
		object.parse("1 + 2")
	elif object is XMLParser:
		object.open_buffer("<a b=\"c\">d</a>".to_utf8_buffer())
		object.read()
	elif object is HashingContext:
		object.start(HashingContext.HASH_SHA256)
	elif object is HMACContext:
		object.start(HashingContext.HASH_SHA256, "a".to_utf8_buffer())
	elif object is AESContext:
		object.start(AESContext.MODE_ECB_ENCRYPT, "0123456789abcdef".to_utf8_buffer())
	elif object is AudioStreamRandomizer:
		for i in 3:
			object.add_stream(-1, ready("AudioStreamGenerator", false))
	elif object is AudioStreamInteractive:
		object.clip_count = 3
		object.add_transition(0, 1, AudioStreamInteractive.TRANSITION_FROM_TIME_IMMEDIATE, AudioStreamInteractive.TRANSITION_TO_TIME_START, AudioStreamInteractive.FADE_DISABLED, 0.5)
	elif object is SkeletonModification2DCCDIK:
		object.ccdik_data_chain_length = 3
	elif object is SkeletonModification2DFABRIK:
		object.fabrik_data_chain_length = 3
	elif object is SkeletonModification2DJiggle:
		object.jiggle_data_chain_length = 3
	elif object is SkeletonProfile and not object is SkeletonProfileHumanoid:
		object.group_size = 3
		object.bone_size = 3
	elif object is SceneReplicationConfig:
		object.add_property("Child:position")
	elif object is VisualShaderNodeGroupBase:
		for i in 3:
			object.add_input_port(i, VisualShaderNode.PORT_TYPE_SCALAR, "abc"[i])
			object.add_output_port(i, VisualShaderNode.PORT_TYPE_SCALAR, "def"[i])
	elif object is AudioStreamPlaylist or object is AudioStreamSynchronized:
		object.stream_count = 3
	elif object is LabelSettings:
		object.stacked_outline_count = 3
		object.stacked_shadow_count = 3
	elif object is CodeHighlighter:
		object.add_keyword_color("a", Color.RED)
		object.add_member_keyword_color("a", Color.RED)
		object.add_color_region("a", "b", Color.RED)
	elif object is SkeletonModificationStack2D:
		object.modification_count = 3
	elif object is Skin:
		for i in 3:
			object.add_bind(i, Transform3D.IDENTITY)
	elif object is PolygonPathFinder:
		object.setup(OUTLINE, [0, 1, 1, 2, 2, 3, 3, 0])
	elif object is AnimationNodeStateMachine or object is AnimationNodeBlendTree:
		for label: String in ["a", "b"]:
			object.add_node(label, ready("AnimationNodeAnimation", false))
		if object is AnimationNodeStateMachine:
			object.add_transition("a", "b", ready("AnimationNodeStateMachineTransition", false))
	elif object is AnimationNodeTransition:
		object.input_count = 3
	elif object is AnimationNodeBlendSpace1D or object is AnimationNodeBlendSpace2D:
		for i in 3:
			object.add_blend_point(ready("AnimationNodeAnimation", false), i * 0.5 if object is AnimationNodeBlendSpace1D else Vector2(i, i * i) * 0.2)
	elif object is VisualShader:
		object.add_node(VisualShader.TYPE_VERTEX, VisualShaderNodeFloatConstant.new(), Vector2(1, 2), 2)
	elif object is GDScript:
		object.source_code = "extends Node\n"


func prepare_animation(animation: Animation) -> void:
	animation.length = 2.0
	for type: int in [Animation.TYPE_VALUE, Animation.TYPE_POSITION_3D, Animation.TYPE_METHOD, Animation.TYPE_BEZIER, Animation.TYPE_AUDIO, Animation.TYPE_ANIMATION, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D, Animation.TYPE_BLEND_SHAPE]:
		var track := animation.add_track(type)
		animation.track_set_path(track, "Child:position")
		for time: float in [0.0, 1.0]:
			match type:
				Animation.TYPE_VALUE:
					animation.track_insert_key(track, time, time)
				Animation.TYPE_POSITION_3D:
					animation.position_track_insert_key(track, time, Vector3(time, 1, 2))
				Animation.TYPE_METHOD:
					animation.track_insert_key(track, time, {"method": "a", "args": [1]})
				Animation.TYPE_BEZIER:
					animation.bezier_track_insert_key(track, time, time)
				Animation.TYPE_AUDIO:
					animation.audio_track_insert_key(track, time, ready("AudioStreamGenerator", false))
				Animation.TYPE_ANIMATION:
					animation.animation_track_insert_key(track, time, "a")
				Animation.TYPE_ROTATION_3D:
					animation.rotation_track_insert_key(track, time, Quaternion.IDENTITY)
				Animation.TYPE_SCALE_3D:
					animation.scale_track_insert_key(track, time, Vector3(1, 1 + time, 2))
				Animation.TYPE_BLEND_SHAPE:
					animation.blend_shape_track_insert_key(track, time, time)
	animation.add_marker("a", 0.5)


func prepare_tile(data: TileData) -> void:
	for layer in 2:
		data.add_collision_polygon(layer)
		data.add_occluder_polygon(layer)
		data.set_collision_polygon_points(layer, 0, OUTLINE)


func surface() -> Array:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = TRIANGLE
	arrays[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK])
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(0, 1)])
	return arrays


func prepare_shape(object: Object) -> void:
	if object is ArrayMesh:
		object.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, surface())
	elif object is ImporterMesh:
		object.add_surface(Mesh.PRIMITIVE_TRIANGLES, surface())
	elif object is MeshDataTool:
		object.create_from_surface(ready("ArrayMesh", false), 0)
	elif object is SurfaceTool:
		object.begin(Mesh.PRIMITIVE_TRIANGLES)
		for point in TRIANGLE:
			object.add_vertex(point)
	elif object is MultiMesh:
		object.transform_format = MultiMesh.TRANSFORM_3D
		object.use_colors = true
		object.use_custom_data = true
		object.mesh = ready("ArrayMesh", false)
		object.instance_count = 3
	elif object is MeshLibrary:
		for i in 3:
			object.create_item(i)
			object.set_item_name(i, "abc"[i])
	elif object is NavigationMesh:
		object.vertices = TRIANGLE
		object.add_polygon([0, 1, 2])
	elif object is NavigationPolygon:
		object.vertices = OUTLINE
		object.add_polygon([0, 1, 2, 3])
		object.add_outline(OUTLINE)
	elif object is TileSet:
		prepare_tiles(object)
	elif object is TileSetAtlasSource:
		var texture: PlaceholderTexture2D = PlaceholderTexture2D.new()
		texture.size = Vector2(64, 64)
		object.texture = texture
		object.texture_region_size = Vector2i(16, 16)
		object.create_tile(Vector2i.ZERO)
	elif object is TileSetScenesCollectionSource:
		object.create_scene_tile(ready("PackedScene", false), 0)
	elif object is ImmediateMesh:
		object.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	elif object is TileMapPattern:
		object.set_cell(Vector2i.ZERO, 0, Vector2i.ZERO)


func prepare_tiles(tiles: TileSet) -> void:
	for i in 2:
		tiles.add_physics_layer()
		tiles.add_navigation_layer()
		tiles.add_occlusion_layer()
		tiles.add_custom_data_layer()
		tiles.add_terrain_set()
		tiles.add_terrain(0)
	tiles.add_source(ready("TileSetAtlasSource", false), 0)
	tiles.add_pattern(ready("TileMapPattern", false))
