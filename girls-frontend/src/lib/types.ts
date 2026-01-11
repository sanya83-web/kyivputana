export type ServisesData = {
    order: number;
    id: number;
    name_localized: string;
    slug?: string;
}[];

export type GirlsShortData = {
    id: number;
    slug?: string;
    name: string;
    height: number;
    weight: number;
    is_verified: boolean;
    age: number;
	main_photo: string;
	min_price: number;
}[];

export type GirlFullData = {
	lang: string;
	params: {
		service_ids: Array<any>;
	};
	name: string;
	phone: string;
	telegram: string;
	whatsapp: string;
	height: number;
	weight: number;
	breast_size: number;
	has_tattoo: boolean;
	has_piercing: boolean;
	is_verified: boolean;
	id: number;
	slug: string;
	photos: Array<{
		file_url: string;
		order: number;
	}>;
	prices: Array<{
		hours: number;
		current_cost: number;
		old_cost?: number;
	}>;
	services: Array<{
		additional_cost: number;
		name_localized: string;
	}>;
	districts: Array<{
		id: number;
		name_localized: string;
		slug: string;
	}>;
	metros: Array<{
		id: number;
		name_localized: string;
		slug: string;
	}>;
	hair_color_localized: string;
	ethnicity_localized: string;
	body_type_localized: string;
	breast_type_localized: string;
	age: number;
	description_localized: string;
	meta_title_localized?: string;
	meta_description_localized?: string;
	categories: Array<{
		slug: string;
		name_localized: string;
	}>;
};
