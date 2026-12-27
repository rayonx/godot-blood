#include "interface.h"

static GDExtensionInterfaceGetGodotVersion p_get_godot_version;
static GDExtensionInterfaceGetGodotVersion2 p_get_godot_version2;
static GDExtensionInterfaceMemAlloc p_mem_alloc;
static GDExtensionInterfaceMemRealloc p_mem_realloc;
static GDExtensionInterfaceMemFree p_mem_free;
static GDExtensionInterfaceMemAlloc2 p_mem_alloc2;
static GDExtensionInterfaceMemRealloc2 p_mem_realloc2;
static GDExtensionInterfaceMemFree2 p_mem_free2;
static GDExtensionInterfacePrintError p_print_error;
static GDExtensionInterfacePrintErrorWithMessage p_print_error_with_message;
static GDExtensionInterfacePrintWarning p_print_warning;
static GDExtensionInterfacePrintWarningWithMessage p_print_warning_with_message;
static GDExtensionInterfacePrintScriptError p_print_script_error;
static GDExtensionInterfacePrintScriptErrorWithMessage p_print_script_error_with_message;
static GDExtensionInterfaceGetNativeStructSize p_get_native_struct_size;
static GDExtensionInterfaceVariantNewCopy p_variant_new_copy;
static GDExtensionInterfaceVariantNewNil p_variant_new_nil;
static GDExtensionInterfaceVariantDestroy p_variant_destroy;
static GDExtensionInterfaceVariantCall p_variant_call;
static GDExtensionInterfaceVariantCallStatic p_variant_call_static;
static GDExtensionInterfaceVariantEvaluate p_variant_evaluate;
static GDExtensionInterfaceVariantSet p_variant_set;
static GDExtensionInterfaceVariantSetNamed p_variant_set_named;
static GDExtensionInterfaceVariantSetKeyed p_variant_set_keyed;
static GDExtensionInterfaceVariantSetIndexed p_variant_set_indexed;
static GDExtensionInterfaceVariantGet p_variant_get;
static GDExtensionInterfaceVariantGetNamed p_variant_get_named;
static GDExtensionInterfaceVariantGetKeyed p_variant_get_keyed;
static GDExtensionInterfaceVariantGetIndexed p_variant_get_indexed;
static GDExtensionInterfaceVariantIterInit p_variant_iter_init;
static GDExtensionInterfaceVariantIterNext p_variant_iter_next;
static GDExtensionInterfaceVariantIterGet p_variant_iter_get;
static GDExtensionInterfaceVariantHash p_variant_hash;
static GDExtensionInterfaceVariantRecursiveHash p_variant_recursive_hash;
static GDExtensionInterfaceVariantHashCompare p_variant_hash_compare;
static GDExtensionInterfaceVariantBooleanize p_variant_booleanize;
static GDExtensionInterfaceVariantDuplicate p_variant_duplicate;
static GDExtensionInterfaceVariantStringify p_variant_stringify;
static GDExtensionInterfaceVariantGetType p_variant_get_type;
static GDExtensionInterfaceVariantHasMethod p_variant_has_method;
static GDExtensionInterfaceVariantHasMember p_variant_has_member;
static GDExtensionInterfaceVariantHasKey p_variant_has_key;
static GDExtensionInterfaceVariantGetObjectInstanceId p_variant_get_object_instance_id;
static GDExtensionInterfaceVariantGetTypeName p_variant_get_type_name;
static GDExtensionInterfaceVariantGetTypeByName p_variant_get_type_by_name;
static GDExtensionInterfaceVariantCanConvert p_variant_can_convert;
static GDExtensionInterfaceVariantCanConvertStrict p_variant_can_convert_strict;
static GDExtensionInterfaceGetVariantFromTypeConstructor p_get_variant_from_type_constructor;
static GDExtensionInterfaceGetVariantToTypeConstructor p_get_variant_to_type_constructor;
static GDExtensionInterfaceGetVariantGetInternalPtrFunc p_variant_get_ptr_internal_getter;
static GDExtensionInterfaceVariantGetPtrOperatorEvaluator p_variant_get_ptr_operator_evaluator;
static GDExtensionInterfaceVariantGetPtrBuiltinMethod p_variant_get_ptr_builtin_method;
static GDExtensionInterfaceVariantGetPtrConstructor p_variant_get_ptr_constructor;
static GDExtensionInterfaceVariantGetPtrDestructor p_variant_get_ptr_destructor;
static GDExtensionInterfaceVariantConstruct p_variant_construct;
static GDExtensionInterfaceVariantGetPtrSetter p_variant_get_ptr_setter;
static GDExtensionInterfaceVariantGetPtrGetter p_variant_get_ptr_getter;
static GDExtensionInterfaceVariantGetPtrIndexedSetter p_variant_get_ptr_indexed_setter;
static GDExtensionInterfaceVariantGetPtrIndexedGetter p_variant_get_ptr_indexed_getter;
static GDExtensionInterfaceVariantGetPtrKeyedSetter p_variant_get_ptr_keyed_setter;
static GDExtensionInterfaceVariantGetPtrKeyedGetter p_variant_get_ptr_keyed_getter;
static GDExtensionInterfaceVariantGetPtrKeyedChecker p_variant_get_ptr_keyed_checker;
static GDExtensionInterfaceVariantGetConstantValue p_variant_get_constant_value;
static GDExtensionInterfaceVariantGetPtrUtilityFunction p_variant_get_ptr_utility_function;
static GDExtensionInterfaceStringNewWithLatin1Chars p_string_new_with_latin1_chars;
static GDExtensionInterfaceStringNewWithUtf8Chars p_string_new_with_utf8_chars;
static GDExtensionInterfaceStringNewWithUtf16Chars p_string_new_with_utf16_chars;
static GDExtensionInterfaceStringNewWithUtf32Chars p_string_new_with_utf32_chars;
static GDExtensionInterfaceStringNewWithWideChars p_string_new_with_wide_chars;
static GDExtensionInterfaceStringNewWithLatin1CharsAndLen p_string_new_with_latin1_chars_and_len;
static GDExtensionInterfaceStringNewWithUtf8CharsAndLen p_string_new_with_utf8_chars_and_len;
static GDExtensionInterfaceStringNewWithUtf8CharsAndLen2 p_string_new_with_utf8_chars_and_len2;
static GDExtensionInterfaceStringNewWithUtf16CharsAndLen p_string_new_with_utf16_chars_and_len;
static GDExtensionInterfaceStringNewWithUtf16CharsAndLen2 p_string_new_with_utf16_chars_and_len2;
static GDExtensionInterfaceStringNewWithUtf32CharsAndLen p_string_new_with_utf32_chars_and_len;
static GDExtensionInterfaceStringNewWithWideCharsAndLen p_string_new_with_wide_chars_and_len;
static GDExtensionInterfaceStringToLatin1Chars p_string_to_latin1_chars;
static GDExtensionInterfaceStringToUtf8Chars p_string_to_utf8_chars;
static GDExtensionInterfaceStringToUtf16Chars p_string_to_utf16_chars;
static GDExtensionInterfaceStringToUtf32Chars p_string_to_utf32_chars;
static GDExtensionInterfaceStringToWideChars p_string_to_wide_chars;
static GDExtensionInterfaceStringOperatorIndex p_string_operator_index;
static GDExtensionInterfaceStringOperatorIndexConst p_string_operator_index_const;
static GDExtensionInterfaceStringOperatorPlusEqString p_string_operator_plus_eq_string;
static GDExtensionInterfaceStringOperatorPlusEqChar p_string_operator_plus_eq_char;
static GDExtensionInterfaceStringOperatorPlusEqCstr p_string_operator_plus_eq_cstr;
static GDExtensionInterfaceStringOperatorPlusEqWcstr p_string_operator_plus_eq_wcstr;
static GDExtensionInterfaceStringOperatorPlusEqC32str p_string_operator_plus_eq_c32str;
static GDExtensionInterfaceStringResize p_string_resize;
static GDExtensionInterfaceStringNameNewWithLatin1Chars p_string_name_new_with_latin1_chars;
static GDExtensionInterfaceStringNameNewWithUtf8Chars p_string_name_new_with_utf8_chars;
static GDExtensionInterfaceStringNameNewWithUtf8CharsAndLen p_string_name_new_with_utf8_chars_and_len;
static GDExtensionInterfaceXmlParserOpenBuffer p_xml_parser_open_buffer;
static GDExtensionInterfaceFileAccessStoreBuffer p_file_access_store_buffer;
static GDExtensionInterfaceFileAccessGetBuffer p_file_access_get_buffer;
static GDExtensionInterfaceImagePtrw p_image_ptrw;
static GDExtensionInterfaceImagePtr p_image_ptr;
static GDExtensionInterfaceWorkerThreadPoolAddNativeGroupTask p_worker_thread_pool_add_native_group_task;
static GDExtensionInterfaceWorkerThreadPoolAddNativeTask p_worker_thread_pool_add_native_task;
static GDExtensionInterfacePackedByteArrayOperatorIndex p_packed_byte_array_operator_index;
static GDExtensionInterfacePackedByteArrayOperatorIndexConst p_packed_byte_array_operator_index_const;
static GDExtensionInterfacePackedFloat32ArrayOperatorIndex p_packed_float32_array_operator_index;
static GDExtensionInterfacePackedFloat32ArrayOperatorIndexConst p_packed_float32_array_operator_index_const;
static GDExtensionInterfacePackedFloat64ArrayOperatorIndex p_packed_float64_array_operator_index;
static GDExtensionInterfacePackedFloat64ArrayOperatorIndexConst p_packed_float64_array_operator_index_const;
static GDExtensionInterfacePackedInt32ArrayOperatorIndex p_packed_int32_array_operator_index;
static GDExtensionInterfacePackedInt32ArrayOperatorIndexConst p_packed_int32_array_operator_index_const;
static GDExtensionInterfacePackedInt64ArrayOperatorIndex p_packed_int64_array_operator_index;
static GDExtensionInterfacePackedInt64ArrayOperatorIndexConst p_packed_int64_array_operator_index_const;
static GDExtensionInterfacePackedStringArrayOperatorIndex p_packed_string_array_operator_index;
static GDExtensionInterfacePackedStringArrayOperatorIndexConst p_packed_string_array_operator_index_const;
static GDExtensionInterfacePackedVector2ArrayOperatorIndex p_packed_vector2_array_operator_index;
static GDExtensionInterfacePackedVector2ArrayOperatorIndexConst p_packed_vector2_array_operator_index_const;
static GDExtensionInterfacePackedVector3ArrayOperatorIndex p_packed_vector3_array_operator_index;
static GDExtensionInterfacePackedVector3ArrayOperatorIndexConst p_packed_vector3_array_operator_index_const;
static GDExtensionInterfacePackedVector4ArrayOperatorIndex p_packed_vector4_array_operator_index;
static GDExtensionInterfacePackedVector4ArrayOperatorIndexConst p_packed_vector4_array_operator_index_const;
static GDExtensionInterfacePackedColorArrayOperatorIndex p_packed_color_array_operator_index;
static GDExtensionInterfacePackedColorArrayOperatorIndexConst p_packed_color_array_operator_index_const;
static GDExtensionInterfaceArrayOperatorIndex p_array_operator_index;
static GDExtensionInterfaceArrayOperatorIndexConst p_array_operator_index_const;
static GDExtensionInterfaceArrayRef p_array_ref;
static GDExtensionInterfaceArraySetTyped p_array_set_typed;
static GDExtensionInterfaceDictionaryOperatorIndex p_dictionary_operator_index;
static GDExtensionInterfaceDictionaryOperatorIndexConst p_dictionary_operator_index_const;
static GDExtensionInterfaceDictionarySetTyped p_dictionary_set_typed;
static GDExtensionInterfaceObjectMethodBindCall p_object_method_bind_call;
static GDExtensionInterfaceObjectMethodBindPtrcall p_object_method_bind_ptrcall;
static GDExtensionInterfaceObjectDestroy p_object_destroy;
static GDExtensionInterfaceGlobalGetSingleton p_global_get_singleton;
static GDExtensionInterfaceObjectGetInstanceBinding p_object_get_instance_binding;
static GDExtensionInterfaceObjectSetInstanceBinding p_object_set_instance_binding;
static GDExtensionInterfaceObjectFreeInstanceBinding p_object_free_instance_binding;
static GDExtensionInterfaceObjectSetInstance p_object_set_instance;
static GDExtensionInterfaceObjectGetClassName p_object_get_class_name;
static GDExtensionInterfaceObjectCastTo p_object_cast_to;
static GDExtensionInterfaceObjectGetInstanceFromId p_object_get_instance_from_id;
static GDExtensionInterfaceObjectGetInstanceId p_object_get_instance_id;
static GDExtensionInterfaceObjectHasScriptMethod p_object_has_script_method;
static GDExtensionInterfaceObjectCallScriptMethod p_object_call_script_method;
static GDExtensionInterfaceRefGetObject p_ref_get_object;
static GDExtensionInterfaceRefSetObject p_ref_set_object;
static GDExtensionInterfaceScriptInstanceCreate p_script_instance_create;
static GDExtensionInterfaceScriptInstanceCreate2 p_script_instance_create2;
static GDExtensionInterfaceScriptInstanceCreate3 p_script_instance_create3;
static GDExtensionInterfacePlaceHolderScriptInstanceCreate p_placeholder_script_instance_create;
static GDExtensionInterfacePlaceHolderScriptInstanceUpdate p_placeholder_script_instance_update;
static GDExtensionInterfaceObjectGetScriptInstance p_object_get_script_instance;
static GDExtensionInterfaceObjectSetScriptInstance p_object_set_script_instance;
static GDExtensionInterfaceCallableCustomCreate p_callable_custom_create;
static GDExtensionInterfaceCallableCustomCreate2 p_callable_custom_create2;
static GDExtensionInterfaceCallableCustomGetUserData p_callable_custom_get_userdata;
static GDExtensionInterfaceClassdbConstructObject p_classdb_construct_object;
static GDExtensionInterfaceClassdbConstructObject2 p_classdb_construct_object2;
static GDExtensionInterfaceClassdbConstructObject3 p_classdb_construct_object3;
static GDExtensionInterfaceClassdbGetMethodBind p_classdb_get_method_bind;
static GDExtensionInterfaceClassdbGetClassTag p_classdb_get_class_tag;
static GDExtensionInterfaceClassdbRegisterExtensionClass p_classdb_register_extension_class;
static GDExtensionInterfaceClassdbRegisterExtensionClass2 p_classdb_register_extension_class2;
static GDExtensionInterfaceClassdbRegisterExtensionClass3 p_classdb_register_extension_class3;
static GDExtensionInterfaceClassdbRegisterExtensionClass4 p_classdb_register_extension_class4;
static GDExtensionInterfaceClassdbRegisterExtensionClass5 p_classdb_register_extension_class5;
static GDExtensionInterfaceClassdbRegisterExtensionClass6 p_classdb_register_extension_class6;
static GDExtensionInterfaceClassdbRegisterExtensionClassMethod p_classdb_register_extension_class_method;
static GDExtensionInterfaceClassdbRegisterExtensionClassVirtualMethod p_classdb_register_extension_class_virtual_method;
static GDExtensionInterfaceClassdbRegisterExtensionClassIntegerConstant p_classdb_register_extension_class_integer_constant;
static GDExtensionInterfaceClassdbRegisterExtensionClassProperty p_classdb_register_extension_class_property;
static GDExtensionInterfaceClassdbRegisterExtensionClassPropertyIndexed p_classdb_register_extension_class_property_indexed;
static GDExtensionInterfaceClassdbRegisterExtensionClassPropertyGroup p_classdb_register_extension_class_property_group;
static GDExtensionInterfaceClassdbRegisterExtensionClassPropertySubgroup p_classdb_register_extension_class_property_subgroup;
static GDExtensionInterfaceClassdbRegisterExtensionClassSignal p_classdb_register_extension_class_signal;
static GDExtensionInterfaceClassdbUnregisterExtensionClass p_classdb_unregister_extension_class;
static GDExtensionInterfaceGetLibraryPath p_get_library_path;
static GDExtensionInterfaceEditorAddPlugin p_editor_add_plugin;
static GDExtensionInterfaceEditorRemovePlugin p_editor_remove_plugin;
static GDExtensionsInterfaceEditorHelpLoadXmlFromUtf8Chars p_editor_help_load_xml_from_utf8_chars;
static GDExtensionsInterfaceEditorHelpLoadXmlFromUtf8CharsAndLen p_editor_help_load_xml_from_utf8_chars_and_len;
static GDExtensionInterfaceEditorRegisterGetClassesUsedCallback p_editor_register_get_classes_used_callback;
static GDExtensionInterfaceRegisterMainLoopCallbacks p_register_main_loop_callbacks;

GDExtensionBool gb_interface_load(GDExtensionInterfaceGetProcAddress p_get_proc_address) {
	if (!(p_get_godot_version = (GDExtensionInterfaceGetGodotVersion)(void *)p_get_proc_address("get_godot_version"))) return 0;
	if (!(p_get_godot_version2 = (GDExtensionInterfaceGetGodotVersion2)(void *)p_get_proc_address("get_godot_version2"))) return 0;
	if (!(p_mem_alloc = (GDExtensionInterfaceMemAlloc)(void *)p_get_proc_address("mem_alloc"))) return 0;
	if (!(p_mem_realloc = (GDExtensionInterfaceMemRealloc)(void *)p_get_proc_address("mem_realloc"))) return 0;
	if (!(p_mem_free = (GDExtensionInterfaceMemFree)(void *)p_get_proc_address("mem_free"))) return 0;
	if (!(p_mem_alloc2 = (GDExtensionInterfaceMemAlloc2)(void *)p_get_proc_address("mem_alloc2"))) return 0;
	if (!(p_mem_realloc2 = (GDExtensionInterfaceMemRealloc2)(void *)p_get_proc_address("mem_realloc2"))) return 0;
	if (!(p_mem_free2 = (GDExtensionInterfaceMemFree2)(void *)p_get_proc_address("mem_free2"))) return 0;
	if (!(p_print_error = (GDExtensionInterfacePrintError)(void *)p_get_proc_address("print_error"))) return 0;
	if (!(p_print_error_with_message = (GDExtensionInterfacePrintErrorWithMessage)(void *)p_get_proc_address("print_error_with_message"))) return 0;
	if (!(p_print_warning = (GDExtensionInterfacePrintWarning)(void *)p_get_proc_address("print_warning"))) return 0;
	if (!(p_print_warning_with_message = (GDExtensionInterfacePrintWarningWithMessage)(void *)p_get_proc_address("print_warning_with_message"))) return 0;
	if (!(p_print_script_error = (GDExtensionInterfacePrintScriptError)(void *)p_get_proc_address("print_script_error"))) return 0;
	if (!(p_print_script_error_with_message = (GDExtensionInterfacePrintScriptErrorWithMessage)(void *)p_get_proc_address("print_script_error_with_message"))) return 0;
	if (!(p_get_native_struct_size = (GDExtensionInterfaceGetNativeStructSize)(void *)p_get_proc_address("get_native_struct_size"))) return 0;
	if (!(p_variant_new_copy = (GDExtensionInterfaceVariantNewCopy)(void *)p_get_proc_address("variant_new_copy"))) return 0;
	if (!(p_variant_new_nil = (GDExtensionInterfaceVariantNewNil)(void *)p_get_proc_address("variant_new_nil"))) return 0;
	if (!(p_variant_destroy = (GDExtensionInterfaceVariantDestroy)(void *)p_get_proc_address("variant_destroy"))) return 0;
	if (!(p_variant_call = (GDExtensionInterfaceVariantCall)(void *)p_get_proc_address("variant_call"))) return 0;
	if (!(p_variant_call_static = (GDExtensionInterfaceVariantCallStatic)(void *)p_get_proc_address("variant_call_static"))) return 0;
	if (!(p_variant_evaluate = (GDExtensionInterfaceVariantEvaluate)(void *)p_get_proc_address("variant_evaluate"))) return 0;
	if (!(p_variant_set = (GDExtensionInterfaceVariantSet)(void *)p_get_proc_address("variant_set"))) return 0;
	if (!(p_variant_set_named = (GDExtensionInterfaceVariantSetNamed)(void *)p_get_proc_address("variant_set_named"))) return 0;
	if (!(p_variant_set_keyed = (GDExtensionInterfaceVariantSetKeyed)(void *)p_get_proc_address("variant_set_keyed"))) return 0;
	if (!(p_variant_set_indexed = (GDExtensionInterfaceVariantSetIndexed)(void *)p_get_proc_address("variant_set_indexed"))) return 0;
	if (!(p_variant_get = (GDExtensionInterfaceVariantGet)(void *)p_get_proc_address("variant_get"))) return 0;
	if (!(p_variant_get_named = (GDExtensionInterfaceVariantGetNamed)(void *)p_get_proc_address("variant_get_named"))) return 0;
	if (!(p_variant_get_keyed = (GDExtensionInterfaceVariantGetKeyed)(void *)p_get_proc_address("variant_get_keyed"))) return 0;
	if (!(p_variant_get_indexed = (GDExtensionInterfaceVariantGetIndexed)(void *)p_get_proc_address("variant_get_indexed"))) return 0;
	if (!(p_variant_iter_init = (GDExtensionInterfaceVariantIterInit)(void *)p_get_proc_address("variant_iter_init"))) return 0;
	if (!(p_variant_iter_next = (GDExtensionInterfaceVariantIterNext)(void *)p_get_proc_address("variant_iter_next"))) return 0;
	if (!(p_variant_iter_get = (GDExtensionInterfaceVariantIterGet)(void *)p_get_proc_address("variant_iter_get"))) return 0;
	if (!(p_variant_hash = (GDExtensionInterfaceVariantHash)(void *)p_get_proc_address("variant_hash"))) return 0;
	if (!(p_variant_recursive_hash = (GDExtensionInterfaceVariantRecursiveHash)(void *)p_get_proc_address("variant_recursive_hash"))) return 0;
	if (!(p_variant_hash_compare = (GDExtensionInterfaceVariantHashCompare)(void *)p_get_proc_address("variant_hash_compare"))) return 0;
	if (!(p_variant_booleanize = (GDExtensionInterfaceVariantBooleanize)(void *)p_get_proc_address("variant_booleanize"))) return 0;
	if (!(p_variant_duplicate = (GDExtensionInterfaceVariantDuplicate)(void *)p_get_proc_address("variant_duplicate"))) return 0;
	if (!(p_variant_stringify = (GDExtensionInterfaceVariantStringify)(void *)p_get_proc_address("variant_stringify"))) return 0;
	if (!(p_variant_get_type = (GDExtensionInterfaceVariantGetType)(void *)p_get_proc_address("variant_get_type"))) return 0;
	if (!(p_variant_has_method = (GDExtensionInterfaceVariantHasMethod)(void *)p_get_proc_address("variant_has_method"))) return 0;
	if (!(p_variant_has_member = (GDExtensionInterfaceVariantHasMember)(void *)p_get_proc_address("variant_has_member"))) return 0;
	if (!(p_variant_has_key = (GDExtensionInterfaceVariantHasKey)(void *)p_get_proc_address("variant_has_key"))) return 0;
	if (!(p_variant_get_object_instance_id = (GDExtensionInterfaceVariantGetObjectInstanceId)(void *)p_get_proc_address("variant_get_object_instance_id"))) return 0;
	if (!(p_variant_get_type_name = (GDExtensionInterfaceVariantGetTypeName)(void *)p_get_proc_address("variant_get_type_name"))) return 0;
	if (!(p_variant_get_type_by_name = (GDExtensionInterfaceVariantGetTypeByName)(void *)p_get_proc_address("variant_get_type_by_name"))) return 0;
	if (!(p_variant_can_convert = (GDExtensionInterfaceVariantCanConvert)(void *)p_get_proc_address("variant_can_convert"))) return 0;
	if (!(p_variant_can_convert_strict = (GDExtensionInterfaceVariantCanConvertStrict)(void *)p_get_proc_address("variant_can_convert_strict"))) return 0;
	if (!(p_get_variant_from_type_constructor = (GDExtensionInterfaceGetVariantFromTypeConstructor)(void *)p_get_proc_address("get_variant_from_type_constructor"))) return 0;
	if (!(p_get_variant_to_type_constructor = (GDExtensionInterfaceGetVariantToTypeConstructor)(void *)p_get_proc_address("get_variant_to_type_constructor"))) return 0;
	if (!(p_variant_get_ptr_internal_getter = (GDExtensionInterfaceGetVariantGetInternalPtrFunc)(void *)p_get_proc_address("variant_get_ptr_internal_getter"))) return 0;
	if (!(p_variant_get_ptr_operator_evaluator = (GDExtensionInterfaceVariantGetPtrOperatorEvaluator)(void *)p_get_proc_address("variant_get_ptr_operator_evaluator"))) return 0;
	if (!(p_variant_get_ptr_builtin_method = (GDExtensionInterfaceVariantGetPtrBuiltinMethod)(void *)p_get_proc_address("variant_get_ptr_builtin_method"))) return 0;
	if (!(p_variant_get_ptr_constructor = (GDExtensionInterfaceVariantGetPtrConstructor)(void *)p_get_proc_address("variant_get_ptr_constructor"))) return 0;
	if (!(p_variant_get_ptr_destructor = (GDExtensionInterfaceVariantGetPtrDestructor)(void *)p_get_proc_address("variant_get_ptr_destructor"))) return 0;
	if (!(p_variant_construct = (GDExtensionInterfaceVariantConstruct)(void *)p_get_proc_address("variant_construct"))) return 0;
	if (!(p_variant_get_ptr_setter = (GDExtensionInterfaceVariantGetPtrSetter)(void *)p_get_proc_address("variant_get_ptr_setter"))) return 0;
	if (!(p_variant_get_ptr_getter = (GDExtensionInterfaceVariantGetPtrGetter)(void *)p_get_proc_address("variant_get_ptr_getter"))) return 0;
	if (!(p_variant_get_ptr_indexed_setter = (GDExtensionInterfaceVariantGetPtrIndexedSetter)(void *)p_get_proc_address("variant_get_ptr_indexed_setter"))) return 0;
	if (!(p_variant_get_ptr_indexed_getter = (GDExtensionInterfaceVariantGetPtrIndexedGetter)(void *)p_get_proc_address("variant_get_ptr_indexed_getter"))) return 0;
	if (!(p_variant_get_ptr_keyed_setter = (GDExtensionInterfaceVariantGetPtrKeyedSetter)(void *)p_get_proc_address("variant_get_ptr_keyed_setter"))) return 0;
	if (!(p_variant_get_ptr_keyed_getter = (GDExtensionInterfaceVariantGetPtrKeyedGetter)(void *)p_get_proc_address("variant_get_ptr_keyed_getter"))) return 0;
	if (!(p_variant_get_ptr_keyed_checker = (GDExtensionInterfaceVariantGetPtrKeyedChecker)(void *)p_get_proc_address("variant_get_ptr_keyed_checker"))) return 0;
	if (!(p_variant_get_constant_value = (GDExtensionInterfaceVariantGetConstantValue)(void *)p_get_proc_address("variant_get_constant_value"))) return 0;
	if (!(p_variant_get_ptr_utility_function = (GDExtensionInterfaceVariantGetPtrUtilityFunction)(void *)p_get_proc_address("variant_get_ptr_utility_function"))) return 0;
	if (!(p_string_new_with_latin1_chars = (GDExtensionInterfaceStringNewWithLatin1Chars)(void *)p_get_proc_address("string_new_with_latin1_chars"))) return 0;
	if (!(p_string_new_with_utf8_chars = (GDExtensionInterfaceStringNewWithUtf8Chars)(void *)p_get_proc_address("string_new_with_utf8_chars"))) return 0;
	if (!(p_string_new_with_utf16_chars = (GDExtensionInterfaceStringNewWithUtf16Chars)(void *)p_get_proc_address("string_new_with_utf16_chars"))) return 0;
	if (!(p_string_new_with_utf32_chars = (GDExtensionInterfaceStringNewWithUtf32Chars)(void *)p_get_proc_address("string_new_with_utf32_chars"))) return 0;
	if (!(p_string_new_with_wide_chars = (GDExtensionInterfaceStringNewWithWideChars)(void *)p_get_proc_address("string_new_with_wide_chars"))) return 0;
	if (!(p_string_new_with_latin1_chars_and_len = (GDExtensionInterfaceStringNewWithLatin1CharsAndLen)(void *)p_get_proc_address("string_new_with_latin1_chars_and_len"))) return 0;
	if (!(p_string_new_with_utf8_chars_and_len = (GDExtensionInterfaceStringNewWithUtf8CharsAndLen)(void *)p_get_proc_address("string_new_with_utf8_chars_and_len"))) return 0;
	if (!(p_string_new_with_utf8_chars_and_len2 = (GDExtensionInterfaceStringNewWithUtf8CharsAndLen2)(void *)p_get_proc_address("string_new_with_utf8_chars_and_len2"))) return 0;
	if (!(p_string_new_with_utf16_chars_and_len = (GDExtensionInterfaceStringNewWithUtf16CharsAndLen)(void *)p_get_proc_address("string_new_with_utf16_chars_and_len"))) return 0;
	if (!(p_string_new_with_utf16_chars_and_len2 = (GDExtensionInterfaceStringNewWithUtf16CharsAndLen2)(void *)p_get_proc_address("string_new_with_utf16_chars_and_len2"))) return 0;
	if (!(p_string_new_with_utf32_chars_and_len = (GDExtensionInterfaceStringNewWithUtf32CharsAndLen)(void *)p_get_proc_address("string_new_with_utf32_chars_and_len"))) return 0;
	if (!(p_string_new_with_wide_chars_and_len = (GDExtensionInterfaceStringNewWithWideCharsAndLen)(void *)p_get_proc_address("string_new_with_wide_chars_and_len"))) return 0;
	if (!(p_string_to_latin1_chars = (GDExtensionInterfaceStringToLatin1Chars)(void *)p_get_proc_address("string_to_latin1_chars"))) return 0;
	if (!(p_string_to_utf8_chars = (GDExtensionInterfaceStringToUtf8Chars)(void *)p_get_proc_address("string_to_utf8_chars"))) return 0;
	if (!(p_string_to_utf16_chars = (GDExtensionInterfaceStringToUtf16Chars)(void *)p_get_proc_address("string_to_utf16_chars"))) return 0;
	if (!(p_string_to_utf32_chars = (GDExtensionInterfaceStringToUtf32Chars)(void *)p_get_proc_address("string_to_utf32_chars"))) return 0;
	if (!(p_string_to_wide_chars = (GDExtensionInterfaceStringToWideChars)(void *)p_get_proc_address("string_to_wide_chars"))) return 0;
	if (!(p_string_operator_index = (GDExtensionInterfaceStringOperatorIndex)(void *)p_get_proc_address("string_operator_index"))) return 0;
	if (!(p_string_operator_index_const = (GDExtensionInterfaceStringOperatorIndexConst)(void *)p_get_proc_address("string_operator_index_const"))) return 0;
	if (!(p_string_operator_plus_eq_string = (GDExtensionInterfaceStringOperatorPlusEqString)(void *)p_get_proc_address("string_operator_plus_eq_string"))) return 0;
	if (!(p_string_operator_plus_eq_char = (GDExtensionInterfaceStringOperatorPlusEqChar)(void *)p_get_proc_address("string_operator_plus_eq_char"))) return 0;
	if (!(p_string_operator_plus_eq_cstr = (GDExtensionInterfaceStringOperatorPlusEqCstr)(void *)p_get_proc_address("string_operator_plus_eq_cstr"))) return 0;
	if (!(p_string_operator_plus_eq_wcstr = (GDExtensionInterfaceStringOperatorPlusEqWcstr)(void *)p_get_proc_address("string_operator_plus_eq_wcstr"))) return 0;
	if (!(p_string_operator_plus_eq_c32str = (GDExtensionInterfaceStringOperatorPlusEqC32str)(void *)p_get_proc_address("string_operator_plus_eq_c32str"))) return 0;
	if (!(p_string_resize = (GDExtensionInterfaceStringResize)(void *)p_get_proc_address("string_resize"))) return 0;
	if (!(p_string_name_new_with_latin1_chars = (GDExtensionInterfaceStringNameNewWithLatin1Chars)(void *)p_get_proc_address("string_name_new_with_latin1_chars"))) return 0;
	if (!(p_string_name_new_with_utf8_chars = (GDExtensionInterfaceStringNameNewWithUtf8Chars)(void *)p_get_proc_address("string_name_new_with_utf8_chars"))) return 0;
	if (!(p_string_name_new_with_utf8_chars_and_len = (GDExtensionInterfaceStringNameNewWithUtf8CharsAndLen)(void *)p_get_proc_address("string_name_new_with_utf8_chars_and_len"))) return 0;
	if (!(p_xml_parser_open_buffer = (GDExtensionInterfaceXmlParserOpenBuffer)(void *)p_get_proc_address("xml_parser_open_buffer"))) return 0;
	if (!(p_file_access_store_buffer = (GDExtensionInterfaceFileAccessStoreBuffer)(void *)p_get_proc_address("file_access_store_buffer"))) return 0;
	if (!(p_file_access_get_buffer = (GDExtensionInterfaceFileAccessGetBuffer)(void *)p_get_proc_address("file_access_get_buffer"))) return 0;
	if (!(p_image_ptrw = (GDExtensionInterfaceImagePtrw)(void *)p_get_proc_address("image_ptrw"))) return 0;
	if (!(p_image_ptr = (GDExtensionInterfaceImagePtr)(void *)p_get_proc_address("image_ptr"))) return 0;
	if (!(p_worker_thread_pool_add_native_group_task = (GDExtensionInterfaceWorkerThreadPoolAddNativeGroupTask)(void *)p_get_proc_address("worker_thread_pool_add_native_group_task"))) return 0;
	if (!(p_worker_thread_pool_add_native_task = (GDExtensionInterfaceWorkerThreadPoolAddNativeTask)(void *)p_get_proc_address("worker_thread_pool_add_native_task"))) return 0;
	if (!(p_packed_byte_array_operator_index = (GDExtensionInterfacePackedByteArrayOperatorIndex)(void *)p_get_proc_address("packed_byte_array_operator_index"))) return 0;
	if (!(p_packed_byte_array_operator_index_const = (GDExtensionInterfacePackedByteArrayOperatorIndexConst)(void *)p_get_proc_address("packed_byte_array_operator_index_const"))) return 0;
	if (!(p_packed_float32_array_operator_index = (GDExtensionInterfacePackedFloat32ArrayOperatorIndex)(void *)p_get_proc_address("packed_float32_array_operator_index"))) return 0;
	if (!(p_packed_float32_array_operator_index_const = (GDExtensionInterfacePackedFloat32ArrayOperatorIndexConst)(void *)p_get_proc_address("packed_float32_array_operator_index_const"))) return 0;
	if (!(p_packed_float64_array_operator_index = (GDExtensionInterfacePackedFloat64ArrayOperatorIndex)(void *)p_get_proc_address("packed_float64_array_operator_index"))) return 0;
	if (!(p_packed_float64_array_operator_index_const = (GDExtensionInterfacePackedFloat64ArrayOperatorIndexConst)(void *)p_get_proc_address("packed_float64_array_operator_index_const"))) return 0;
	if (!(p_packed_int32_array_operator_index = (GDExtensionInterfacePackedInt32ArrayOperatorIndex)(void *)p_get_proc_address("packed_int32_array_operator_index"))) return 0;
	if (!(p_packed_int32_array_operator_index_const = (GDExtensionInterfacePackedInt32ArrayOperatorIndexConst)(void *)p_get_proc_address("packed_int32_array_operator_index_const"))) return 0;
	if (!(p_packed_int64_array_operator_index = (GDExtensionInterfacePackedInt64ArrayOperatorIndex)(void *)p_get_proc_address("packed_int64_array_operator_index"))) return 0;
	if (!(p_packed_int64_array_operator_index_const = (GDExtensionInterfacePackedInt64ArrayOperatorIndexConst)(void *)p_get_proc_address("packed_int64_array_operator_index_const"))) return 0;
	if (!(p_packed_string_array_operator_index = (GDExtensionInterfacePackedStringArrayOperatorIndex)(void *)p_get_proc_address("packed_string_array_operator_index"))) return 0;
	if (!(p_packed_string_array_operator_index_const = (GDExtensionInterfacePackedStringArrayOperatorIndexConst)(void *)p_get_proc_address("packed_string_array_operator_index_const"))) return 0;
	if (!(p_packed_vector2_array_operator_index = (GDExtensionInterfacePackedVector2ArrayOperatorIndex)(void *)p_get_proc_address("packed_vector2_array_operator_index"))) return 0;
	if (!(p_packed_vector2_array_operator_index_const = (GDExtensionInterfacePackedVector2ArrayOperatorIndexConst)(void *)p_get_proc_address("packed_vector2_array_operator_index_const"))) return 0;
	if (!(p_packed_vector3_array_operator_index = (GDExtensionInterfacePackedVector3ArrayOperatorIndex)(void *)p_get_proc_address("packed_vector3_array_operator_index"))) return 0;
	if (!(p_packed_vector3_array_operator_index_const = (GDExtensionInterfacePackedVector3ArrayOperatorIndexConst)(void *)p_get_proc_address("packed_vector3_array_operator_index_const"))) return 0;
	if (!(p_packed_vector4_array_operator_index = (GDExtensionInterfacePackedVector4ArrayOperatorIndex)(void *)p_get_proc_address("packed_vector4_array_operator_index"))) return 0;
	if (!(p_packed_vector4_array_operator_index_const = (GDExtensionInterfacePackedVector4ArrayOperatorIndexConst)(void *)p_get_proc_address("packed_vector4_array_operator_index_const"))) return 0;
	if (!(p_packed_color_array_operator_index = (GDExtensionInterfacePackedColorArrayOperatorIndex)(void *)p_get_proc_address("packed_color_array_operator_index"))) return 0;
	if (!(p_packed_color_array_operator_index_const = (GDExtensionInterfacePackedColorArrayOperatorIndexConst)(void *)p_get_proc_address("packed_color_array_operator_index_const"))) return 0;
	if (!(p_array_operator_index = (GDExtensionInterfaceArrayOperatorIndex)(void *)p_get_proc_address("array_operator_index"))) return 0;
	if (!(p_array_operator_index_const = (GDExtensionInterfaceArrayOperatorIndexConst)(void *)p_get_proc_address("array_operator_index_const"))) return 0;
	if (!(p_array_ref = (GDExtensionInterfaceArrayRef)(void *)p_get_proc_address("array_ref"))) return 0;
	if (!(p_array_set_typed = (GDExtensionInterfaceArraySetTyped)(void *)p_get_proc_address("array_set_typed"))) return 0;
	if (!(p_dictionary_operator_index = (GDExtensionInterfaceDictionaryOperatorIndex)(void *)p_get_proc_address("dictionary_operator_index"))) return 0;
	if (!(p_dictionary_operator_index_const = (GDExtensionInterfaceDictionaryOperatorIndexConst)(void *)p_get_proc_address("dictionary_operator_index_const"))) return 0;
	if (!(p_dictionary_set_typed = (GDExtensionInterfaceDictionarySetTyped)(void *)p_get_proc_address("dictionary_set_typed"))) return 0;
	if (!(p_object_method_bind_call = (GDExtensionInterfaceObjectMethodBindCall)(void *)p_get_proc_address("object_method_bind_call"))) return 0;
	if (!(p_object_method_bind_ptrcall = (GDExtensionInterfaceObjectMethodBindPtrcall)(void *)p_get_proc_address("object_method_bind_ptrcall"))) return 0;
	if (!(p_object_destroy = (GDExtensionInterfaceObjectDestroy)(void *)p_get_proc_address("object_destroy"))) return 0;
	if (!(p_global_get_singleton = (GDExtensionInterfaceGlobalGetSingleton)(void *)p_get_proc_address("global_get_singleton"))) return 0;
	if (!(p_object_get_instance_binding = (GDExtensionInterfaceObjectGetInstanceBinding)(void *)p_get_proc_address("object_get_instance_binding"))) return 0;
	if (!(p_object_set_instance_binding = (GDExtensionInterfaceObjectSetInstanceBinding)(void *)p_get_proc_address("object_set_instance_binding"))) return 0;
	if (!(p_object_free_instance_binding = (GDExtensionInterfaceObjectFreeInstanceBinding)(void *)p_get_proc_address("object_free_instance_binding"))) return 0;
	if (!(p_object_set_instance = (GDExtensionInterfaceObjectSetInstance)(void *)p_get_proc_address("object_set_instance"))) return 0;
	if (!(p_object_get_class_name = (GDExtensionInterfaceObjectGetClassName)(void *)p_get_proc_address("object_get_class_name"))) return 0;
	if (!(p_object_cast_to = (GDExtensionInterfaceObjectCastTo)(void *)p_get_proc_address("object_cast_to"))) return 0;
	if (!(p_object_get_instance_from_id = (GDExtensionInterfaceObjectGetInstanceFromId)(void *)p_get_proc_address("object_get_instance_from_id"))) return 0;
	if (!(p_object_get_instance_id = (GDExtensionInterfaceObjectGetInstanceId)(void *)p_get_proc_address("object_get_instance_id"))) return 0;
	if (!(p_object_has_script_method = (GDExtensionInterfaceObjectHasScriptMethod)(void *)p_get_proc_address("object_has_script_method"))) return 0;
	if (!(p_object_call_script_method = (GDExtensionInterfaceObjectCallScriptMethod)(void *)p_get_proc_address("object_call_script_method"))) return 0;
	if (!(p_ref_get_object = (GDExtensionInterfaceRefGetObject)(void *)p_get_proc_address("ref_get_object"))) return 0;
	if (!(p_ref_set_object = (GDExtensionInterfaceRefSetObject)(void *)p_get_proc_address("ref_set_object"))) return 0;
	if (!(p_script_instance_create = (GDExtensionInterfaceScriptInstanceCreate)(void *)p_get_proc_address("script_instance_create"))) return 0;
	if (!(p_script_instance_create2 = (GDExtensionInterfaceScriptInstanceCreate2)(void *)p_get_proc_address("script_instance_create2"))) return 0;
	if (!(p_script_instance_create3 = (GDExtensionInterfaceScriptInstanceCreate3)(void *)p_get_proc_address("script_instance_create3"))) return 0;
	if (!(p_placeholder_script_instance_create = (GDExtensionInterfacePlaceHolderScriptInstanceCreate)(void *)p_get_proc_address("placeholder_script_instance_create"))) return 0;
	if (!(p_placeholder_script_instance_update = (GDExtensionInterfacePlaceHolderScriptInstanceUpdate)(void *)p_get_proc_address("placeholder_script_instance_update"))) return 0;
	if (!(p_object_get_script_instance = (GDExtensionInterfaceObjectGetScriptInstance)(void *)p_get_proc_address("object_get_script_instance"))) return 0;
	if (!(p_object_set_script_instance = (GDExtensionInterfaceObjectSetScriptInstance)(void *)p_get_proc_address("object_set_script_instance"))) return 0;
	if (!(p_callable_custom_create = (GDExtensionInterfaceCallableCustomCreate)(void *)p_get_proc_address("callable_custom_create"))) return 0;
	if (!(p_callable_custom_create2 = (GDExtensionInterfaceCallableCustomCreate2)(void *)p_get_proc_address("callable_custom_create2"))) return 0;
	if (!(p_callable_custom_get_userdata = (GDExtensionInterfaceCallableCustomGetUserData)(void *)p_get_proc_address("callable_custom_get_userdata"))) return 0;
	if (!(p_classdb_construct_object = (GDExtensionInterfaceClassdbConstructObject)(void *)p_get_proc_address("classdb_construct_object"))) return 0;
	if (!(p_classdb_construct_object2 = (GDExtensionInterfaceClassdbConstructObject2)(void *)p_get_proc_address("classdb_construct_object2"))) return 0;
	if (!(p_classdb_construct_object3 = (GDExtensionInterfaceClassdbConstructObject3)(void *)p_get_proc_address("classdb_construct_object3"))) return 0;
	if (!(p_classdb_get_method_bind = (GDExtensionInterfaceClassdbGetMethodBind)(void *)p_get_proc_address("classdb_get_method_bind"))) return 0;
	if (!(p_classdb_get_class_tag = (GDExtensionInterfaceClassdbGetClassTag)(void *)p_get_proc_address("classdb_get_class_tag"))) return 0;
	if (!(p_classdb_register_extension_class = (GDExtensionInterfaceClassdbRegisterExtensionClass)(void *)p_get_proc_address("classdb_register_extension_class"))) return 0;
	if (!(p_classdb_register_extension_class2 = (GDExtensionInterfaceClassdbRegisterExtensionClass2)(void *)p_get_proc_address("classdb_register_extension_class2"))) return 0;
	if (!(p_classdb_register_extension_class3 = (GDExtensionInterfaceClassdbRegisterExtensionClass3)(void *)p_get_proc_address("classdb_register_extension_class3"))) return 0;
	if (!(p_classdb_register_extension_class4 = (GDExtensionInterfaceClassdbRegisterExtensionClass4)(void *)p_get_proc_address("classdb_register_extension_class4"))) return 0;
	if (!(p_classdb_register_extension_class5 = (GDExtensionInterfaceClassdbRegisterExtensionClass5)(void *)p_get_proc_address("classdb_register_extension_class5"))) return 0;
	if (!(p_classdb_register_extension_class6 = (GDExtensionInterfaceClassdbRegisterExtensionClass6)(void *)p_get_proc_address("classdb_register_extension_class6"))) return 0;
	if (!(p_classdb_register_extension_class_method = (GDExtensionInterfaceClassdbRegisterExtensionClassMethod)(void *)p_get_proc_address("classdb_register_extension_class_method"))) return 0;
	if (!(p_classdb_register_extension_class_virtual_method = (GDExtensionInterfaceClassdbRegisterExtensionClassVirtualMethod)(void *)p_get_proc_address("classdb_register_extension_class_virtual_method"))) return 0;
	if (!(p_classdb_register_extension_class_integer_constant = (GDExtensionInterfaceClassdbRegisterExtensionClassIntegerConstant)(void *)p_get_proc_address("classdb_register_extension_class_integer_constant"))) return 0;
	if (!(p_classdb_register_extension_class_property = (GDExtensionInterfaceClassdbRegisterExtensionClassProperty)(void *)p_get_proc_address("classdb_register_extension_class_property"))) return 0;
	if (!(p_classdb_register_extension_class_property_indexed = (GDExtensionInterfaceClassdbRegisterExtensionClassPropertyIndexed)(void *)p_get_proc_address("classdb_register_extension_class_property_indexed"))) return 0;
	if (!(p_classdb_register_extension_class_property_group = (GDExtensionInterfaceClassdbRegisterExtensionClassPropertyGroup)(void *)p_get_proc_address("classdb_register_extension_class_property_group"))) return 0;
	if (!(p_classdb_register_extension_class_property_subgroup = (GDExtensionInterfaceClassdbRegisterExtensionClassPropertySubgroup)(void *)p_get_proc_address("classdb_register_extension_class_property_subgroup"))) return 0;
	if (!(p_classdb_register_extension_class_signal = (GDExtensionInterfaceClassdbRegisterExtensionClassSignal)(void *)p_get_proc_address("classdb_register_extension_class_signal"))) return 0;
	if (!(p_classdb_unregister_extension_class = (GDExtensionInterfaceClassdbUnregisterExtensionClass)(void *)p_get_proc_address("classdb_unregister_extension_class"))) return 0;
	if (!(p_get_library_path = (GDExtensionInterfaceGetLibraryPath)(void *)p_get_proc_address("get_library_path"))) return 0;
	if (!(p_editor_add_plugin = (GDExtensionInterfaceEditorAddPlugin)(void *)p_get_proc_address("editor_add_plugin"))) return 0;
	if (!(p_editor_remove_plugin = (GDExtensionInterfaceEditorRemovePlugin)(void *)p_get_proc_address("editor_remove_plugin"))) return 0;
	if (!(p_editor_help_load_xml_from_utf8_chars = (GDExtensionsInterfaceEditorHelpLoadXmlFromUtf8Chars)(void *)p_get_proc_address("editor_help_load_xml_from_utf8_chars"))) return 0;
	if (!(p_editor_help_load_xml_from_utf8_chars_and_len = (GDExtensionsInterfaceEditorHelpLoadXmlFromUtf8CharsAndLen)(void *)p_get_proc_address("editor_help_load_xml_from_utf8_chars_and_len"))) return 0;
	if (!(p_editor_register_get_classes_used_callback = (GDExtensionInterfaceEditorRegisterGetClassesUsedCallback)(void *)p_get_proc_address("editor_register_get_classes_used_callback"))) return 0;
	if (!(p_register_main_loop_callbacks = (GDExtensionInterfaceRegisterMainLoopCallbacks)(void *)p_get_proc_address("register_main_loop_callbacks"))) return 0;
	return 1;
}

void gb_get_godot_version(GDExtensionGodotVersion *r_godot_version) {
	p_get_godot_version(r_godot_version);
}

void gb_get_godot_version2(GDExtensionGodotVersion2 *r_godot_version) {
	p_get_godot_version2(r_godot_version);
}

void *gb_mem_alloc(size_t p_bytes) {
	return p_mem_alloc(p_bytes);
}

void *gb_mem_realloc(void *p_ptr, size_t p_bytes) {
	return p_mem_realloc(p_ptr, p_bytes);
}

void gb_mem_free(void *p_ptr) {
	p_mem_free(p_ptr);
}

void *gb_mem_alloc2(size_t p_bytes, GDExtensionBool p_pad_align) {
	return p_mem_alloc2(p_bytes, p_pad_align);
}

void *gb_mem_realloc2(void *p_ptr, size_t p_bytes, GDExtensionBool p_pad_align) {
	return p_mem_realloc2(p_ptr, p_bytes, p_pad_align);
}

void gb_mem_free2(void *p_ptr, GDExtensionBool p_pad_align) {
	p_mem_free2(p_ptr, p_pad_align);
}

void gb_print_error(const char *p_description, const char *p_function, const char *p_file, int32_t p_line, GDExtensionBool p_editor_notify) {
	p_print_error(p_description, p_function, p_file, p_line, p_editor_notify);
}

void gb_print_error_with_message(const char *p_description, const char *p_message, const char *p_function, const char *p_file, int32_t p_line, GDExtensionBool p_editor_notify) {
	p_print_error_with_message(p_description, p_message, p_function, p_file, p_line, p_editor_notify);
}

void gb_print_warning(const char *p_description, const char *p_function, const char *p_file, int32_t p_line, GDExtensionBool p_editor_notify) {
	p_print_warning(p_description, p_function, p_file, p_line, p_editor_notify);
}

void gb_print_warning_with_message(const char *p_description, const char *p_message, const char *p_function, const char *p_file, int32_t p_line, GDExtensionBool p_editor_notify) {
	p_print_warning_with_message(p_description, p_message, p_function, p_file, p_line, p_editor_notify);
}

void gb_print_script_error(const char *p_description, const char *p_function, const char *p_file, int32_t p_line, GDExtensionBool p_editor_notify) {
	p_print_script_error(p_description, p_function, p_file, p_line, p_editor_notify);
}

void gb_print_script_error_with_message(const char *p_description, const char *p_message, const char *p_function, const char *p_file, int32_t p_line, GDExtensionBool p_editor_notify) {
	p_print_script_error_with_message(p_description, p_message, p_function, p_file, p_line, p_editor_notify);
}

uint64_t gb_get_native_struct_size(GDExtensionConstStringNamePtr p_name) {
	return p_get_native_struct_size(p_name);
}

void gb_variant_new_copy(GDExtensionUninitializedVariantPtr r_dest, GDExtensionConstVariantPtr p_src) {
	p_variant_new_copy(r_dest, p_src);
}

void gb_variant_new_nil(GDExtensionUninitializedVariantPtr r_dest) {
	p_variant_new_nil(r_dest);
}

void gb_variant_destroy(GDExtensionVariantPtr p_self) {
	p_variant_destroy(p_self);
}

void gb_variant_call(GDExtensionVariantPtr p_self, GDExtensionConstStringNamePtr p_method, const GDExtensionConstVariantPtr *p_args, GDExtensionInt p_argument_count, GDExtensionUninitializedVariantPtr r_return, GDExtensionCallError *r_error) {
	p_variant_call(p_self, p_method, p_args, p_argument_count, r_return, r_error);
}

void gb_variant_call_static(GDExtensionVariantType p_type, GDExtensionConstStringNamePtr p_method, const GDExtensionConstVariantPtr *p_args, GDExtensionInt p_argument_count, GDExtensionUninitializedVariantPtr r_return, GDExtensionCallError *r_error) {
	p_variant_call_static(p_type, p_method, p_args, p_argument_count, r_return, r_error);
}

void gb_variant_evaluate(GDExtensionVariantOperator p_op, GDExtensionConstVariantPtr p_a, GDExtensionConstVariantPtr p_b, GDExtensionUninitializedVariantPtr r_return, GDExtensionBool *r_valid) {
	p_variant_evaluate(p_op, p_a, p_b, r_return, r_valid);
}

void gb_variant_set(GDExtensionVariantPtr p_self, GDExtensionConstVariantPtr p_key, GDExtensionConstVariantPtr p_value, GDExtensionBool *r_valid) {
	p_variant_set(p_self, p_key, p_value, r_valid);
}

void gb_variant_set_named(GDExtensionVariantPtr p_self, GDExtensionConstStringNamePtr p_key, GDExtensionConstVariantPtr p_value, GDExtensionBool *r_valid) {
	p_variant_set_named(p_self, p_key, p_value, r_valid);
}

void gb_variant_set_keyed(GDExtensionVariantPtr p_self, GDExtensionConstVariantPtr p_key, GDExtensionConstVariantPtr p_value, GDExtensionBool *r_valid) {
	p_variant_set_keyed(p_self, p_key, p_value, r_valid);
}

void gb_variant_set_indexed(GDExtensionVariantPtr p_self, GDExtensionInt p_index, GDExtensionConstVariantPtr p_value, GDExtensionBool *r_valid, GDExtensionBool *r_oob) {
	p_variant_set_indexed(p_self, p_index, p_value, r_valid, r_oob);
}

void gb_variant_get(GDExtensionConstVariantPtr p_self, GDExtensionConstVariantPtr p_key, GDExtensionUninitializedVariantPtr r_ret, GDExtensionBool *r_valid) {
	p_variant_get(p_self, p_key, r_ret, r_valid);
}

void gb_variant_get_named(GDExtensionConstVariantPtr p_self, GDExtensionConstStringNamePtr p_key, GDExtensionUninitializedVariantPtr r_ret, GDExtensionBool *r_valid) {
	p_variant_get_named(p_self, p_key, r_ret, r_valid);
}

void gb_variant_get_keyed(GDExtensionConstVariantPtr p_self, GDExtensionConstVariantPtr p_key, GDExtensionUninitializedVariantPtr r_ret, GDExtensionBool *r_valid) {
	p_variant_get_keyed(p_self, p_key, r_ret, r_valid);
}

void gb_variant_get_indexed(GDExtensionConstVariantPtr p_self, GDExtensionInt p_index, GDExtensionUninitializedVariantPtr r_ret, GDExtensionBool *r_valid, GDExtensionBool *r_oob) {
	p_variant_get_indexed(p_self, p_index, r_ret, r_valid, r_oob);
}

GDExtensionBool gb_variant_iter_init(GDExtensionConstVariantPtr p_self, GDExtensionUninitializedVariantPtr r_iter, GDExtensionBool *r_valid) {
	return p_variant_iter_init(p_self, r_iter, r_valid);
}

GDExtensionBool gb_variant_iter_next(GDExtensionConstVariantPtr p_self, GDExtensionVariantPtr r_iter, GDExtensionBool *r_valid) {
	return p_variant_iter_next(p_self, r_iter, r_valid);
}

void gb_variant_iter_get(GDExtensionConstVariantPtr p_self, GDExtensionVariantPtr r_iter, GDExtensionUninitializedVariantPtr r_ret, GDExtensionBool *r_valid) {
	p_variant_iter_get(p_self, r_iter, r_ret, r_valid);
}

GDExtensionInt gb_variant_hash(GDExtensionConstVariantPtr p_self) {
	return p_variant_hash(p_self);
}

GDExtensionInt gb_variant_recursive_hash(GDExtensionConstVariantPtr p_self, GDExtensionInt p_recursion_count) {
	return p_variant_recursive_hash(p_self, p_recursion_count);
}

GDExtensionBool gb_variant_hash_compare(GDExtensionConstVariantPtr p_self, GDExtensionConstVariantPtr p_other) {
	return p_variant_hash_compare(p_self, p_other);
}

GDExtensionBool gb_variant_booleanize(GDExtensionConstVariantPtr p_self) {
	return p_variant_booleanize(p_self);
}

void gb_variant_duplicate(GDExtensionConstVariantPtr p_self, GDExtensionVariantPtr r_ret, GDExtensionBool p_deep) {
	p_variant_duplicate(p_self, r_ret, p_deep);
}

void gb_variant_stringify(GDExtensionConstVariantPtr p_self, GDExtensionStringPtr r_ret) {
	p_variant_stringify(p_self, r_ret);
}

GDExtensionVariantType gb_variant_get_type(GDExtensionConstVariantPtr p_self) {
	return p_variant_get_type(p_self);
}

GDExtensionBool gb_variant_has_method(GDExtensionConstVariantPtr p_self, GDExtensionConstStringNamePtr p_method) {
	return p_variant_has_method(p_self, p_method);
}

GDExtensionBool gb_variant_has_member(GDExtensionVariantType p_type, GDExtensionConstStringNamePtr p_member) {
	return p_variant_has_member(p_type, p_member);
}

GDExtensionBool gb_variant_has_key(GDExtensionConstVariantPtr p_self, GDExtensionConstVariantPtr p_key, GDExtensionBool *r_valid) {
	return p_variant_has_key(p_self, p_key, r_valid);
}

GDObjectInstanceID gb_variant_get_object_instance_id(GDExtensionConstVariantPtr p_self) {
	return p_variant_get_object_instance_id(p_self);
}

void gb_variant_get_type_name(GDExtensionVariantType p_type, GDExtensionUninitializedStringPtr r_name) {
	p_variant_get_type_name(p_type, r_name);
}

GDExtensionVariantType gb_variant_get_type_by_name(GDExtensionConstStringPtr p_type_name) {
	return p_variant_get_type_by_name(p_type_name);
}

GDExtensionBool gb_variant_can_convert(GDExtensionVariantType p_from, GDExtensionVariantType p_to) {
	return p_variant_can_convert(p_from, p_to);
}

GDExtensionBool gb_variant_can_convert_strict(GDExtensionVariantType p_from, GDExtensionVariantType p_to) {
	return p_variant_can_convert_strict(p_from, p_to);
}

GDExtensionVariantFromTypeConstructorFunc gb_get_variant_from_type_constructor(GDExtensionVariantType p_type) {
	return p_get_variant_from_type_constructor(p_type);
}

GDExtensionTypeFromVariantConstructorFunc gb_get_variant_to_type_constructor(GDExtensionVariantType p_type) {
	return p_get_variant_to_type_constructor(p_type);
}

GDExtensionVariantGetInternalPtrFunc gb_variant_get_ptr_internal_getter(GDExtensionVariantType p_type) {
	return p_variant_get_ptr_internal_getter(p_type);
}

GDExtensionPtrOperatorEvaluator gb_variant_get_ptr_operator_evaluator(GDExtensionVariantOperator p_operator, GDExtensionVariantType p_type_a, GDExtensionVariantType p_type_b) {
	return p_variant_get_ptr_operator_evaluator(p_operator, p_type_a, p_type_b);
}

GDExtensionPtrBuiltInMethod gb_variant_get_ptr_builtin_method(GDExtensionVariantType p_type, GDExtensionConstStringNamePtr p_method, GDExtensionInt p_hash) {
	return p_variant_get_ptr_builtin_method(p_type, p_method, p_hash);
}

GDExtensionPtrConstructor gb_variant_get_ptr_constructor(GDExtensionVariantType p_type, int32_t p_constructor) {
	return p_variant_get_ptr_constructor(p_type, p_constructor);
}

GDExtensionPtrDestructor gb_variant_get_ptr_destructor(GDExtensionVariantType p_type) {
	return p_variant_get_ptr_destructor(p_type);
}

void gb_variant_construct(GDExtensionVariantType p_type, GDExtensionUninitializedVariantPtr r_base, const GDExtensionConstVariantPtr *p_args, int32_t p_argument_count, GDExtensionCallError *r_error) {
	p_variant_construct(p_type, r_base, p_args, p_argument_count, r_error);
}

GDExtensionPtrSetter gb_variant_get_ptr_setter(GDExtensionVariantType p_type, GDExtensionConstStringNamePtr p_member) {
	return p_variant_get_ptr_setter(p_type, p_member);
}

GDExtensionPtrGetter gb_variant_get_ptr_getter(GDExtensionVariantType p_type, GDExtensionConstStringNamePtr p_member) {
	return p_variant_get_ptr_getter(p_type, p_member);
}

GDExtensionPtrIndexedSetter gb_variant_get_ptr_indexed_setter(GDExtensionVariantType p_type) {
	return p_variant_get_ptr_indexed_setter(p_type);
}

GDExtensionPtrIndexedGetter gb_variant_get_ptr_indexed_getter(GDExtensionVariantType p_type) {
	return p_variant_get_ptr_indexed_getter(p_type);
}

GDExtensionPtrKeyedSetter gb_variant_get_ptr_keyed_setter(GDExtensionVariantType p_type) {
	return p_variant_get_ptr_keyed_setter(p_type);
}

GDExtensionPtrKeyedGetter gb_variant_get_ptr_keyed_getter(GDExtensionVariantType p_type) {
	return p_variant_get_ptr_keyed_getter(p_type);
}

GDExtensionPtrKeyedChecker gb_variant_get_ptr_keyed_checker(GDExtensionVariantType p_type) {
	return p_variant_get_ptr_keyed_checker(p_type);
}

void gb_variant_get_constant_value(GDExtensionVariantType p_type, GDExtensionConstStringNamePtr p_constant, GDExtensionUninitializedVariantPtr r_ret) {
	p_variant_get_constant_value(p_type, p_constant, r_ret);
}

GDExtensionPtrUtilityFunction gb_variant_get_ptr_utility_function(GDExtensionConstStringNamePtr p_function, GDExtensionInt p_hash) {
	return p_variant_get_ptr_utility_function(p_function, p_hash);
}

void gb_string_new_with_latin1_chars(GDExtensionUninitializedStringPtr r_dest, const char *p_contents) {
	p_string_new_with_latin1_chars(r_dest, p_contents);
}

void gb_string_new_with_utf8_chars(GDExtensionUninitializedStringPtr r_dest, const char *p_contents) {
	p_string_new_with_utf8_chars(r_dest, p_contents);
}

void gb_string_new_with_utf16_chars(GDExtensionUninitializedStringPtr r_dest, const char16_t *p_contents) {
	p_string_new_with_utf16_chars(r_dest, p_contents);
}

void gb_string_new_with_utf32_chars(GDExtensionUninitializedStringPtr r_dest, const char32_t *p_contents) {
	p_string_new_with_utf32_chars(r_dest, p_contents);
}

void gb_string_new_with_wide_chars(GDExtensionUninitializedStringPtr r_dest, const wchar_t *p_contents) {
	p_string_new_with_wide_chars(r_dest, p_contents);
}

void gb_string_new_with_latin1_chars_and_len(GDExtensionUninitializedStringPtr r_dest, const char *p_contents, GDExtensionInt p_size) {
	p_string_new_with_latin1_chars_and_len(r_dest, p_contents, p_size);
}

void gb_string_new_with_utf8_chars_and_len(GDExtensionUninitializedStringPtr r_dest, const char *p_contents, GDExtensionInt p_size) {
	p_string_new_with_utf8_chars_and_len(r_dest, p_contents, p_size);
}

GDExtensionInt gb_string_new_with_utf8_chars_and_len2(GDExtensionUninitializedStringPtr r_dest, const char *p_contents, GDExtensionInt p_size) {
	return p_string_new_with_utf8_chars_and_len2(r_dest, p_contents, p_size);
}

void gb_string_new_with_utf16_chars_and_len(GDExtensionUninitializedStringPtr r_dest, const char16_t *p_contents, GDExtensionInt p_char_count) {
	p_string_new_with_utf16_chars_and_len(r_dest, p_contents, p_char_count);
}

GDExtensionInt gb_string_new_with_utf16_chars_and_len2(GDExtensionUninitializedStringPtr r_dest, const char16_t *p_contents, GDExtensionInt p_char_count, GDExtensionBool p_default_little_endian) {
	return p_string_new_with_utf16_chars_and_len2(r_dest, p_contents, p_char_count, p_default_little_endian);
}

void gb_string_new_with_utf32_chars_and_len(GDExtensionUninitializedStringPtr r_dest, const char32_t *p_contents, GDExtensionInt p_char_count) {
	p_string_new_with_utf32_chars_and_len(r_dest, p_contents, p_char_count);
}

void gb_string_new_with_wide_chars_and_len(GDExtensionUninitializedStringPtr r_dest, const wchar_t *p_contents, GDExtensionInt p_char_count) {
	p_string_new_with_wide_chars_and_len(r_dest, p_contents, p_char_count);
}

GDExtensionInt gb_string_to_latin1_chars(GDExtensionConstStringPtr p_self, char *r_text, GDExtensionInt p_max_write_length) {
	return p_string_to_latin1_chars(p_self, r_text, p_max_write_length);
}

GDExtensionInt gb_string_to_utf8_chars(GDExtensionConstStringPtr p_self, char *r_text, GDExtensionInt p_max_write_length) {
	return p_string_to_utf8_chars(p_self, r_text, p_max_write_length);
}

GDExtensionInt gb_string_to_utf16_chars(GDExtensionConstStringPtr p_self, char16_t *r_text, GDExtensionInt p_max_write_length) {
	return p_string_to_utf16_chars(p_self, r_text, p_max_write_length);
}

GDExtensionInt gb_string_to_utf32_chars(GDExtensionConstStringPtr p_self, char32_t *r_text, GDExtensionInt p_max_write_length) {
	return p_string_to_utf32_chars(p_self, r_text, p_max_write_length);
}

GDExtensionInt gb_string_to_wide_chars(GDExtensionConstStringPtr p_self, wchar_t *r_text, GDExtensionInt p_max_write_length) {
	return p_string_to_wide_chars(p_self, r_text, p_max_write_length);
}

char32_t *gb_string_operator_index(GDExtensionStringPtr p_self, GDExtensionInt p_index) {
	return p_string_operator_index(p_self, p_index);
}

const char32_t *gb_string_operator_index_const(GDExtensionConstStringPtr p_self, GDExtensionInt p_index) {
	return p_string_operator_index_const(p_self, p_index);
}

void gb_string_operator_plus_eq_string(GDExtensionStringPtr p_self, GDExtensionConstStringPtr p_b) {
	p_string_operator_plus_eq_string(p_self, p_b);
}

void gb_string_operator_plus_eq_char(GDExtensionStringPtr p_self, char32_t p_b) {
	p_string_operator_plus_eq_char(p_self, p_b);
}

void gb_string_operator_plus_eq_cstr(GDExtensionStringPtr p_self, const char *p_b) {
	p_string_operator_plus_eq_cstr(p_self, p_b);
}

void gb_string_operator_plus_eq_wcstr(GDExtensionStringPtr p_self, const wchar_t *p_b) {
	p_string_operator_plus_eq_wcstr(p_self, p_b);
}

void gb_string_operator_plus_eq_c32str(GDExtensionStringPtr p_self, const char32_t *p_b) {
	p_string_operator_plus_eq_c32str(p_self, p_b);
}

GDExtensionInt gb_string_resize(GDExtensionStringPtr p_self, GDExtensionInt p_resize) {
	return p_string_resize(p_self, p_resize);
}

void gb_string_name_new_with_latin1_chars(GDExtensionUninitializedStringNamePtr r_dest, const char *p_contents, GDExtensionBool p_is_static) {
	p_string_name_new_with_latin1_chars(r_dest, p_contents, p_is_static);
}

void gb_string_name_new_with_utf8_chars(GDExtensionUninitializedStringNamePtr r_dest, const char *p_contents) {
	p_string_name_new_with_utf8_chars(r_dest, p_contents);
}

void gb_string_name_new_with_utf8_chars_and_len(GDExtensionUninitializedStringNamePtr r_dest, const char *p_contents, GDExtensionInt p_size) {
	p_string_name_new_with_utf8_chars_and_len(r_dest, p_contents, p_size);
}

GDExtensionInt gb_xml_parser_open_buffer(GDExtensionObjectPtr p_instance, const uint8_t *p_buffer, size_t p_size) {
	return p_xml_parser_open_buffer(p_instance, p_buffer, p_size);
}

void gb_file_access_store_buffer(GDExtensionObjectPtr p_instance, const uint8_t *p_src, uint64_t p_length) {
	p_file_access_store_buffer(p_instance, p_src, p_length);
}

uint64_t gb_file_access_get_buffer(GDExtensionConstObjectPtr p_instance, uint8_t *p_dst, uint64_t p_length) {
	return p_file_access_get_buffer(p_instance, p_dst, p_length);
}

uint8_t *gb_image_ptrw(GDExtensionObjectPtr p_instance) {
	return p_image_ptrw(p_instance);
}

const uint8_t *gb_image_ptr(GDExtensionObjectPtr p_instance) {
	return p_image_ptr(p_instance);
}

int64_t gb_worker_thread_pool_add_native_group_task(GDExtensionObjectPtr p_instance, GDExtensionWorkerThreadPoolGroupTask p_func, void *p_userdata, int32_t p_elements, int32_t p_tasks, GDExtensionBool p_high_priority, GDExtensionConstStringPtr p_description) {
	return p_worker_thread_pool_add_native_group_task(p_instance, p_func, p_userdata, p_elements, p_tasks, p_high_priority, p_description);
}

int64_t gb_worker_thread_pool_add_native_task(GDExtensionObjectPtr p_instance, GDExtensionWorkerThreadPoolTask p_func, void *p_userdata, GDExtensionBool p_high_priority, GDExtensionConstStringPtr p_description) {
	return p_worker_thread_pool_add_native_task(p_instance, p_func, p_userdata, p_high_priority, p_description);
}

uint8_t *gb_packed_byte_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_byte_array_operator_index(p_self, p_index);
}

const uint8_t *gb_packed_byte_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_byte_array_operator_index_const(p_self, p_index);
}

float *gb_packed_float32_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_float32_array_operator_index(p_self, p_index);
}

const float *gb_packed_float32_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_float32_array_operator_index_const(p_self, p_index);
}

double *gb_packed_float64_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_float64_array_operator_index(p_self, p_index);
}

const double *gb_packed_float64_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_float64_array_operator_index_const(p_self, p_index);
}

int32_t *gb_packed_int32_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_int32_array_operator_index(p_self, p_index);
}

const int32_t *gb_packed_int32_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_int32_array_operator_index_const(p_self, p_index);
}

int64_t *gb_packed_int64_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_int64_array_operator_index(p_self, p_index);
}

const int64_t *gb_packed_int64_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_int64_array_operator_index_const(p_self, p_index);
}

GDExtensionStringPtr gb_packed_string_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_string_array_operator_index(p_self, p_index);
}

GDExtensionStringPtr gb_packed_string_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_string_array_operator_index_const(p_self, p_index);
}

GDExtensionTypePtr gb_packed_vector2_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_vector2_array_operator_index(p_self, p_index);
}

GDExtensionTypePtr gb_packed_vector2_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_vector2_array_operator_index_const(p_self, p_index);
}

GDExtensionTypePtr gb_packed_vector3_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_vector3_array_operator_index(p_self, p_index);
}

GDExtensionTypePtr gb_packed_vector3_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_vector3_array_operator_index_const(p_self, p_index);
}

GDExtensionTypePtr gb_packed_vector4_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_vector4_array_operator_index(p_self, p_index);
}

GDExtensionTypePtr gb_packed_vector4_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_vector4_array_operator_index_const(p_self, p_index);
}

GDExtensionTypePtr gb_packed_color_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_color_array_operator_index(p_self, p_index);
}

GDExtensionTypePtr gb_packed_color_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_packed_color_array_operator_index_const(p_self, p_index);
}

GDExtensionVariantPtr gb_array_operator_index(GDExtensionTypePtr p_self, GDExtensionInt p_index) {
	return p_array_operator_index(p_self, p_index);
}

GDExtensionVariantPtr gb_array_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionInt p_index) {
	return p_array_operator_index_const(p_self, p_index);
}

void gb_array_ref(GDExtensionTypePtr p_self, GDExtensionConstTypePtr p_from) {
	p_array_ref(p_self, p_from);
}

void gb_array_set_typed(GDExtensionTypePtr p_self, GDExtensionVariantType p_type, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstVariantPtr p_script) {
	p_array_set_typed(p_self, p_type, p_class_name, p_script);
}

GDExtensionVariantPtr gb_dictionary_operator_index(GDExtensionTypePtr p_self, GDExtensionConstVariantPtr p_key) {
	return p_dictionary_operator_index(p_self, p_key);
}

GDExtensionVariantPtr gb_dictionary_operator_index_const(GDExtensionConstTypePtr p_self, GDExtensionConstVariantPtr p_key) {
	return p_dictionary_operator_index_const(p_self, p_key);
}

void gb_dictionary_set_typed(GDExtensionTypePtr p_self, GDExtensionVariantType p_key_type, GDExtensionConstStringNamePtr p_key_class_name, GDExtensionConstVariantPtr p_key_script, GDExtensionVariantType p_value_type, GDExtensionConstStringNamePtr p_value_class_name, GDExtensionConstVariantPtr p_value_script) {
	p_dictionary_set_typed(p_self, p_key_type, p_key_class_name, p_key_script, p_value_type, p_value_class_name, p_value_script);
}

void gb_object_method_bind_call(GDExtensionMethodBindPtr p_method_bind, GDExtensionObjectPtr p_instance, const GDExtensionConstVariantPtr *p_args, GDExtensionInt p_arg_count, GDExtensionUninitializedVariantPtr r_ret, GDExtensionCallError *r_error) {
	p_object_method_bind_call(p_method_bind, p_instance, p_args, p_arg_count, r_ret, r_error);
}

void gb_object_method_bind_ptrcall(GDExtensionMethodBindPtr p_method_bind, GDExtensionObjectPtr p_instance, const GDExtensionConstTypePtr *p_args, GDExtensionTypePtr r_ret) {
	p_object_method_bind_ptrcall(p_method_bind, p_instance, p_args, r_ret);
}

void gb_object_destroy(GDExtensionObjectPtr p_o) {
	p_object_destroy(p_o);
}

GDExtensionObjectPtr gb_global_get_singleton(GDExtensionConstStringNamePtr p_name) {
	return p_global_get_singleton(p_name);
}

void *gb_object_get_instance_binding(GDExtensionObjectPtr p_o, void *p_token, const GDExtensionInstanceBindingCallbacks *p_callbacks) {
	return p_object_get_instance_binding(p_o, p_token, p_callbacks);
}

void gb_object_set_instance_binding(GDExtensionObjectPtr p_o, void *p_token, void *p_binding, const GDExtensionInstanceBindingCallbacks *p_callbacks) {
	p_object_set_instance_binding(p_o, p_token, p_binding, p_callbacks);
}

void gb_object_free_instance_binding(GDExtensionObjectPtr p_o, void *p_token) {
	p_object_free_instance_binding(p_o, p_token);
}

void gb_object_set_instance(GDExtensionObjectPtr p_o, GDExtensionConstStringNamePtr p_classname, GDExtensionClassInstancePtr p_instance) {
	p_object_set_instance(p_o, p_classname, p_instance);
}

GDExtensionBool gb_object_get_class_name(GDExtensionConstObjectPtr p_object, GDExtensionClassLibraryPtr p_library, GDExtensionUninitializedStringNamePtr r_class_name) {
	return p_object_get_class_name(p_object, p_library, r_class_name);
}

GDExtensionObjectPtr gb_object_cast_to(GDExtensionConstObjectPtr p_object, void *p_class_tag) {
	return p_object_cast_to(p_object, p_class_tag);
}

GDExtensionObjectPtr gb_object_get_instance_from_id(GDObjectInstanceID p_instance_id) {
	return p_object_get_instance_from_id(p_instance_id);
}

GDObjectInstanceID gb_object_get_instance_id(GDExtensionConstObjectPtr p_object) {
	return p_object_get_instance_id(p_object);
}

GDExtensionBool gb_object_has_script_method(GDExtensionConstObjectPtr p_object, GDExtensionConstStringNamePtr p_method) {
	return p_object_has_script_method(p_object, p_method);
}

void gb_object_call_script_method(GDExtensionObjectPtr p_object, GDExtensionConstStringNamePtr p_method, const GDExtensionConstVariantPtr *p_args, GDExtensionInt p_argument_count, GDExtensionUninitializedVariantPtr r_return, GDExtensionCallError *r_error) {
	p_object_call_script_method(p_object, p_method, p_args, p_argument_count, r_return, r_error);
}

GDExtensionObjectPtr gb_ref_get_object(GDExtensionConstRefPtr p_ref) {
	return p_ref_get_object(p_ref);
}

void gb_ref_set_object(GDExtensionRefPtr p_ref, GDExtensionObjectPtr p_object) {
	p_ref_set_object(p_ref, p_object);
}

GDExtensionScriptInstancePtr gb_script_instance_create(const GDExtensionScriptInstanceInfo *p_info, GDExtensionScriptInstanceDataPtr p_instance_data) {
	return p_script_instance_create(p_info, p_instance_data);
}

GDExtensionScriptInstancePtr gb_script_instance_create2(const GDExtensionScriptInstanceInfo2 *p_info, GDExtensionScriptInstanceDataPtr p_instance_data) {
	return p_script_instance_create2(p_info, p_instance_data);
}

GDExtensionScriptInstancePtr gb_script_instance_create3(const GDExtensionScriptInstanceInfo3 *p_info, GDExtensionScriptInstanceDataPtr p_instance_data) {
	return p_script_instance_create3(p_info, p_instance_data);
}

GDExtensionScriptInstancePtr gb_placeholder_script_instance_create(GDExtensionObjectPtr p_language, GDExtensionObjectPtr p_script, GDExtensionObjectPtr p_owner) {
	return p_placeholder_script_instance_create(p_language, p_script, p_owner);
}

void gb_placeholder_script_instance_update(GDExtensionScriptInstancePtr p_placeholder, GDExtensionConstTypePtr p_properties, GDExtensionConstTypePtr p_values) {
	p_placeholder_script_instance_update(p_placeholder, p_properties, p_values);
}

GDExtensionScriptInstanceDataPtr gb_object_get_script_instance(GDExtensionConstObjectPtr p_object, GDExtensionObjectPtr p_language) {
	return p_object_get_script_instance(p_object, p_language);
}

void gb_object_set_script_instance(GDExtensionObjectPtr p_object, GDExtensionScriptInstanceDataPtr p_script_instance) {
	p_object_set_script_instance(p_object, p_script_instance);
}

void gb_callable_custom_create(GDExtensionUninitializedTypePtr r_callable, GDExtensionCallableCustomInfo *p_callable_custom_info) {
	p_callable_custom_create(r_callable, p_callable_custom_info);
}

void gb_callable_custom_create2(GDExtensionUninitializedTypePtr r_callable, GDExtensionCallableCustomInfo2 *p_callable_custom_info) {
	p_callable_custom_create2(r_callable, p_callable_custom_info);
}

void *gb_callable_custom_get_userdata(GDExtensionConstTypePtr p_callable, void *p_token) {
	return p_callable_custom_get_userdata(p_callable, p_token);
}

GDExtensionObjectPtr gb_classdb_construct_object(GDExtensionConstStringNamePtr p_classname) {
	return p_classdb_construct_object(p_classname);
}

GDExtensionObjectPtr gb_classdb_construct_object2(GDExtensionConstStringNamePtr p_classname) {
	return p_classdb_construct_object2(p_classname);
}

GDExtensionObjectPtr gb_classdb_construct_object3(GDExtensionConstStringNamePtr p_classname) {
	return p_classdb_construct_object3(p_classname);
}

GDExtensionMethodBindPtr gb_classdb_get_method_bind(GDExtensionConstStringNamePtr p_classname, GDExtensionConstStringNamePtr p_methodname, GDExtensionInt p_hash) {
	return p_classdb_get_method_bind(p_classname, p_methodname, p_hash);
}

void *gb_classdb_get_class_tag(GDExtensionConstStringNamePtr p_classname) {
	return p_classdb_get_class_tag(p_classname);
}

void gb_classdb_register_extension_class(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_parent_class_name, const GDExtensionClassCreationInfo *p_extension_funcs) {
	p_classdb_register_extension_class(p_library, p_class_name, p_parent_class_name, p_extension_funcs);
}

void gb_classdb_register_extension_class2(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_parent_class_name, const GDExtensionClassCreationInfo2 *p_extension_funcs) {
	p_classdb_register_extension_class2(p_library, p_class_name, p_parent_class_name, p_extension_funcs);
}

void gb_classdb_register_extension_class3(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_parent_class_name, const GDExtensionClassCreationInfo3 *p_extension_funcs) {
	p_classdb_register_extension_class3(p_library, p_class_name, p_parent_class_name, p_extension_funcs);
}

void gb_classdb_register_extension_class4(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_parent_class_name, const GDExtensionClassCreationInfo4 *p_extension_funcs) {
	p_classdb_register_extension_class4(p_library, p_class_name, p_parent_class_name, p_extension_funcs);
}

void gb_classdb_register_extension_class5(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_parent_class_name, const GDExtensionClassCreationInfo5 *p_extension_funcs) {
	p_classdb_register_extension_class5(p_library, p_class_name, p_parent_class_name, p_extension_funcs);
}

void gb_classdb_register_extension_class6(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_parent_class_name, const GDExtensionClassCreationInfo6 *p_extension_funcs) {
	p_classdb_register_extension_class6(p_library, p_class_name, p_parent_class_name, p_extension_funcs);
}

void gb_classdb_register_extension_class_method(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, const GDExtensionClassMethodInfo *p_method_info) {
	p_classdb_register_extension_class_method(p_library, p_class_name, p_method_info);
}

void gb_classdb_register_extension_class_virtual_method(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, const GDExtensionClassVirtualMethodInfo *p_method_info) {
	p_classdb_register_extension_class_virtual_method(p_library, p_class_name, p_method_info);
}

void gb_classdb_register_extension_class_integer_constant(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_enum_name, GDExtensionConstStringNamePtr p_constant_name, GDExtensionInt p_constant_value, GDExtensionBool p_is_bitfield) {
	p_classdb_register_extension_class_integer_constant(p_library, p_class_name, p_enum_name, p_constant_name, p_constant_value, p_is_bitfield);
}

void gb_classdb_register_extension_class_property(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, const GDExtensionPropertyInfo *p_info, GDExtensionConstStringNamePtr p_setter, GDExtensionConstStringNamePtr p_getter) {
	p_classdb_register_extension_class_property(p_library, p_class_name, p_info, p_setter, p_getter);
}

void gb_classdb_register_extension_class_property_indexed(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, const GDExtensionPropertyInfo *p_info, GDExtensionConstStringNamePtr p_setter, GDExtensionConstStringNamePtr p_getter, GDExtensionInt p_index) {
	p_classdb_register_extension_class_property_indexed(p_library, p_class_name, p_info, p_setter, p_getter, p_index);
}

void gb_classdb_register_extension_class_property_group(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringPtr p_group_name, GDExtensionConstStringPtr p_prefix) {
	p_classdb_register_extension_class_property_group(p_library, p_class_name, p_group_name, p_prefix);
}

void gb_classdb_register_extension_class_property_subgroup(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringPtr p_subgroup_name, GDExtensionConstStringPtr p_prefix) {
	p_classdb_register_extension_class_property_subgroup(p_library, p_class_name, p_subgroup_name, p_prefix);
}

void gb_classdb_register_extension_class_signal(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name, GDExtensionConstStringNamePtr p_signal_name, const GDExtensionPropertyInfo *p_argument_info, GDExtensionInt p_argument_count) {
	p_classdb_register_extension_class_signal(p_library, p_class_name, p_signal_name, p_argument_info, p_argument_count);
}

void gb_classdb_unregister_extension_class(GDExtensionClassLibraryPtr p_library, GDExtensionConstStringNamePtr p_class_name) {
	p_classdb_unregister_extension_class(p_library, p_class_name);
}

void gb_get_library_path(GDExtensionClassLibraryPtr p_library, GDExtensionUninitializedStringPtr r_path) {
	p_get_library_path(p_library, r_path);
}

void gb_editor_add_plugin(GDExtensionConstStringNamePtr p_class_name) {
	p_editor_add_plugin(p_class_name);
}

void gb_editor_remove_plugin(GDExtensionConstStringNamePtr p_class_name) {
	p_editor_remove_plugin(p_class_name);
}

void gb_editor_help_load_xml_from_utf8_chars(const char *p_data) {
	p_editor_help_load_xml_from_utf8_chars(p_data);
}

void gb_editor_help_load_xml_from_utf8_chars_and_len(const char *p_data, GDExtensionInt p_size) {
	p_editor_help_load_xml_from_utf8_chars_and_len(p_data, p_size);
}

void gb_editor_register_get_classes_used_callback(GDExtensionClassLibraryPtr p_library, GDExtensionEditorGetClassesUsedCallback p_callback) {
	p_editor_register_get_classes_used_callback(p_library, p_callback);
}

void gb_register_main_loop_callbacks(GDExtensionClassLibraryPtr p_library, const GDExtensionMainLoopCallbacks *p_callbacks) {
	p_register_main_loop_callbacks(p_library, p_callbacks);
}
