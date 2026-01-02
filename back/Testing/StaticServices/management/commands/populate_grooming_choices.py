from django.core.management.base import BaseCommand
from MainApp.models import GroomingCategoryChoice, GroomingServiceChoice


class Command(BaseCommand):
    help = 'Populate Category and Service Choices'

    def handle(self, *args, **kwargs):
        category_choices = [
            (1, 'bathing_and_shampooing', 'Bathing and Shampooing'),
            (2, 'hair_trimming_and_styling', 'Hair Trimming and Styling'),
            (3, 'nail_trimming', 'Nail Trimming'),
            (4, 'ear_cleaning', 'Ear Cleaning'),
            (5, 'brushing_and_de_shedding', 'Brushing and De-Shedding'),
            (6, 'paw_pad_care', 'Paw Pad care'),
            (7, 'fur_coloring', 'Fur Coloring'),
            (8, 'massage_therapy', 'Massage Therapy'),
            (9, 'creative_grooming', 'Creative Grooming'),
        ]

        service_choices = [
            (1, 'moisturising_bath', 'Moisturising Bath'),
            (2, 'paw_foot_soak', 'Paw and Foot Soak'),
            (3, 'ear_cleaning_picking', 'Ear Cleaning and Picking'),
            (4, 'brushing_out_before_bath', 'Brushing-out Before Bath'),
            (5, 'hypo_allergic_bath', 'Hypo-allergic Bath'),
            (6, 'full_body_hair_trimming', 'Full Body Hair Trimming'),
            (7, 'breed_specific_styling', 'Breed Specific Styling'),
            (8, 'face_head_styling', 'Face and Head Styling'),
            (9, 'tai_trimming', 'Tail Trimming'),
            (10, 'feathering_blending', 'Feathering and Blending'),
            (11, 'post_grooming_accessories', 'Post Grooming Accessories'),
            (12, 'special_occasion_styling', 'Special Occasion Styling'),
            (13, 'hygienic_trims', 'Hygienic Trims'),
            (14, 'smooth_stripping_techniques', 'Smooth Stripping Techniques'),
            (15, 'professional_groomers', 'Professional Groomers'),
            (16, 'fur_trimming', 'Fur Trimming'),
            (17, 'coat_curling', 'coat_curling'),
            (18, 'nail_clipping', 'Nail Clipping'),
            (19, 'nail_filling', 'Nail Filling'),
            (20, 'safety_measures', 'Safety Measures'),
            (21, 'nail_grinding', 'Nail Grinding'),
            (22, 'ear_wax_removal', 'Ear Wax Removal'),
            (23, 'cleaning_solution', 'Cleaning Solution'),
            (24, 'cotton_ball_application', 'Cotton Ball Application'),
            (25, 'ear_massage', 'Ear Massage'),
            (26, 'dying_ear_cleaning', 'Dying Ear Cleaning'),
            (27, 'ear_hair_trimming', 'Ear Hair Trimming'),
            (28, 'brushing', 'Brushing'),
            (29, 'de_shedding_treatment', 'De-Shedding Treatment'),
            (30, 'undercoat_removal', 'Undercoat Removal'),
            (31, 'furminator', 'Furminator'),
            (32, 'de_mating', 'De-Mating'),
            (33, 'coat_conditioning', 'Coat Conditioning'),
            (34, 'shedding_control_shampoos', 'Shedding Control Shampoos'),
            (35, 'paw_pad_cleaning', 'Paw Pad Cleaning'),
            (36, 'paw_fur_trimming', 'Paw Fur Trimming'),
            (37, 'moisturising_on_paw_pad', 'Moisturising on Paw Pad'),
            (38, 'paw_massage', 'Paw Massage'),
            (39, 'paw_pad_protection', 'Paw Pad Protection'),
            (40, 'paw_pad_exfoliation', 'Paw Pad Exfoliation'),
            (41, 'paw_pad_pawdicure', 'Paw Pad Pawdicure'),
            (42, 'multi_color_designs', 'Multi-Color Designs'),
            (43, 'safe_non_toxic_dyes', 'Safe and Non-Toxic Dyes'),
            (44, 'temporary_color', 'Temporary Color'),
            (45, 'custom_design', 'Custom Design'),
            (46, 'creative_themes', 'Creative Themes'),
            (47, 'single_color_application', 'Single Color Application'),
            (48, 'pet_friendly_color_process', 'Pet Friendly Color Process'),
            (49, 'gentle_color_removal', 'Gentle Color Removal'),
            (50, 'relaxing_aromatherapy', 'Relaxing Aromatherapy'),
            (51, 'relaxation_massage', 'Relaxation Massage'),
            (52, 'muscle_tension_relief', 'Muscle Tension Relief'),
            (53, 'circulation_enhancement', 'Circulation Enhancement'),
            (54, 'anxiety_stress_reduction', 'Anxiety and Stress Reduction'),
            (55, 'athletic_performance_support', 'Athletic Performance Support'),
            (56, 'coat_skin_health_improve_massage', 'Coat and Skin Heath Improve Massage '),
            (57, 'whimsical_color_designs', 'Whimsical Color Designs'),
            (58, 'paw_dicure_art', 'Paw Dicure Art'),
            (59, 'feather_extension', 'Feather Extension'),
            (60, 'pain_management', 'Pain Management'),
            (61, 'mohawk_styling_hair_cut', 'Mohawk Styling Hair Cut'),
            (62, 'costume_grooming', 'Costume Grooming'),
        ]

        GroomingCategoryChoice.create_category_choices(category_choices)
        GroomingServiceChoice.create_service_choices(service_choices)

        self.stdout.write(self.style.SUCCESS('Successfully populated Grooming category and service choices'))