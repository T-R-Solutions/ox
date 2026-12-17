use super::{ButtonRole, Desktop, Element, EvidenceState, Message, Surface};
use crate::design::{self, CODE_FONT, HEADING_FONT};
use iced::{
    Alignment, Length,
    widget::{
        column, container, mouse_area, row, rule, scrollable, space, stack, text, text_input,
    },
};

// TextInput owns native focus. Observe it after pointer handling, including
// captured clicks, so Desktop's button traversal cannot retain a stale target.
struct TrackedInput<'a> {
    input: Element<'a, Message>,
    id: usize,
}
struct InputFocusProbe(bool);
impl iced::advanced::widget::Operation for InputFocusProbe {
    fn traverse(&mut self, operate: &mut dyn FnMut(&mut dyn iced::advanced::widget::Operation)) {
        operate(self);
    }
    fn focusable(
        &mut self,
        _: Option<&iced::widget::Id>,
        _: iced::Rectangle,
        state: &mut dyn iced::advanced::widget::operation::Focusable,
    ) {
        self.0 |= state.is_focused();
    }
}
impl iced::advanced::Widget<Message, iced::Theme, iced::Renderer> for TrackedInput<'_> {
    fn size(&self) -> iced::Size<Length> {
        self.input.as_widget().size()
    }
    fn size_hint(&self) -> iced::Size<Length> {
        self.input.as_widget().size_hint()
    }
    fn tag(&self) -> iced::advanced::widget::tree::Tag {
        self.input.as_widget().tag()
    }
    fn state(&self) -> iced::advanced::widget::tree::State {
        self.input.as_widget().state()
    }
    fn children(&self) -> Vec<iced::advanced::widget::Tree> {
        self.input.as_widget().children()
    }
    fn diff(&self, tree: &mut iced::advanced::widget::Tree) {
        self.input.as_widget().diff(tree);
    }
    fn layout(
        &mut self,
        tree: &mut iced::advanced::widget::Tree,
        renderer: &iced::Renderer,
        limits: &iced::advanced::layout::Limits,
    ) -> iced::advanced::layout::Node {
        self.input.as_widget_mut().layout(tree, renderer, limits)
    }
    fn operate(
        &mut self,
        tree: &mut iced::advanced::widget::Tree,
        layout: iced::advanced::Layout<'_>,
        renderer: &iced::Renderer,
        operation: &mut dyn iced::advanced::widget::Operation,
    ) {
        self.input
            .as_widget_mut()
            .operate(tree, layout, renderer, operation);
    }
    fn update(
        &mut self,
        tree: &mut iced::advanced::widget::Tree,
        event: &iced::Event,
        layout: iced::advanced::Layout<'_>,
        cursor: iced::mouse::Cursor,
        renderer: &iced::Renderer,
        clipboard: &mut dyn iced::advanced::Clipboard,
        shell: &mut iced::advanced::Shell<'_, Message>,
        viewport: &iced::Rectangle,
    ) {
        self.input.as_widget_mut().update(
            tree, event, layout, cursor, renderer, clipboard, shell, viewport,
        );
        if matches!(
            event,
            iced::Event::Mouse(iced::mouse::Event::ButtonPressed(iced::mouse::Button::Left))
                | iced::Event::Touch(iced::touch::Event::FingerPressed { .. })
        ) {
            let mut focus = InputFocusProbe(false);
            self.input
                .as_widget_mut()
                .operate(tree, layout, renderer, &mut focus);
            if focus.0 {
                shell.publish(Message::InputFocused(self.id));
            }
        }
    }
    fn draw(
        &self,
        tree: &iced::advanced::widget::Tree,
        renderer: &mut iced::Renderer,
        theme: &iced::Theme,
        style: &iced::advanced::renderer::Style,
        layout: iced::advanced::Layout<'_>,
        cursor: iced::mouse::Cursor,
        viewport: &iced::Rectangle,
    ) {
        self.input
            .as_widget()
            .draw(tree, renderer, theme, style, layout, cursor, viewport);
    }
    fn mouse_interaction(
        &self,
        tree: &iced::advanced::widget::Tree,
        layout: iced::advanced::Layout<'_>,
        cursor: iced::mouse::Cursor,
        viewport: &iced::Rectangle,
        renderer: &iced::Renderer,
    ) -> iced::mouse::Interaction {
        self.input
            .as_widget()
            .mouse_interaction(tree, layout, cursor, viewport, renderer)
    }
    fn overlay<'a>(
        &'a mut self,
        tree: &'a mut iced::advanced::widget::Tree,
        layout: iced::advanced::Layout<'a>,
        renderer: &iced::Renderer,
        viewport: &iced::Rectangle,
        translation: iced::Vector,
    ) -> Option<iced::advanced::overlay::Element<'a, Message, iced::Theme, iced::Renderer>> {
        self.input
            .as_widget_mut()
            .overlay(tree, layout, renderer, viewport, translation)
    }
}
impl<'a> From<TrackedInput<'a>> for Element<'a, Message> {
    fn from(input: TrackedInput<'a>) -> Self {
        Self::new(input)
    }
}

impl Desktop {
    pub(super) fn tracked_input<'a>(
        &self,
        input: iced::widget::TextInput<'a, Message>,
        id: usize,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let input = input.style(move |_, status| design::input_style(p, status));
        TrackedInput {
            input: input.into(),
            id,
        }
        .into()
    }

    /// Like [`Self::tracked_input`], keeping the style the caller set.
    pub(super) fn tracked_styled_input(
        input: iced::widget::TextInput<'_, Message>,
        id: usize,
    ) -> Element<'_, Message> {
        TrackedInput {
            input: input.into(),
            id,
        }
        .into()
    }
    pub(super) fn paragraph<'a>(
        &self,
        value: impl Into<std::borrow::Cow<'a, str>>,
    ) -> Element<'a, Message> {
        text(value.into())
            .size(15)
            .color(self.appearance.palette().text_secondary)
            .width(Length::Fill)
            .into()
    }
    fn section<'a>(
        &self,
        title: &'a str,
        caption: &'a str,
        body: Element<'a, Message>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let mut content = column![text(title).font(HEADING_FONT).size(16)];
        if !caption.is_empty() {
            content = content.push(text(caption).size(13).color(p.text_muted));
        }
        content = content
            .push(rule::horizontal(1))
            .push(body)
            .spacing(self.density.gap());
        // Flat docked hierarchy: heading, caption and separator instead of a card.
        container(content)
            .padding([self.density.gap(), 0.0])
            .width(Length::Fill)
            .style(move |_| container::Style {
                text_color: Some(p.text_primary),
                ..Default::default()
            })
            .into()
    }
    pub(super) fn notice<'a>(
        &self,
        title: &'a str,
        description: impl Into<std::borrow::Cow<'a, str>>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        container(
            column![
                text(title)
                    .font(HEADING_FONT)
                    .size(14)
                    .color(p.text_primary),
                text(description.into()).size(14)
            ]
            .spacing(6),
        )
        .padding(12)
        .width(Length::Fill)
        .style(move |_| design::note(p))
        .into()
    }
    /// The one page-level availability banner. Dependency text appears here
    /// only; unavailable actions below state their reason without repeating it.
    pub(super) fn info_bar<'a>(
        &self,
        title: &'a str,
        description: impl Into<std::borrow::Cow<'a, str>>,
    ) -> Element<'a, Message> {
        let p = self.appearance.palette();
        let stripe = container(space::horizontal())
            .width(3)
            .height(Length::Fill)
            .style(move |_| container::Style {
                background: Some(p.selection_indicator.into()),
                ..Default::default()
            });
        container(
            row![
                stripe,
                container(super::icons::icon(super::icons::Kind::Info)).padding([2, 0]),
                column![
                    text(title).font(HEADING_FONT).size(14),
                    text(description.into())
                        .size(14)
                        .color(p.text_secondary)
                        .wrapping(text::Wrapping::WordOrGlyph)
                ]
                .spacing(4)
                .width(Length::Fill)
            ]
            .spacing(10)
            .height(Length::Shrink),
        )
        .padding([10, 12])
        .width(Length::Fill)
        .style(move |_| design::info_bar(p))
        .into()
    }
    fn unavailable<'a>(&self, action: &'a str) -> Element<'a, Message> {
        let p = self.appearance.palette();
        row![
            self.control(900, action, None),
            text("Disponível após a integração do backend")
                .size(13)
                .color(p.text_muted)
        ]
        .spacing(12)
        .align_y(Alignment::Center)
        .wrap()
        .into()
    }
    pub(super) fn evidence_badge(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let state = EvidenceState::from_status(&self.status);
        let (fg, bg) = if self.busy {
            (p.domain_execution_fg, p.domain_execution_bg)
        } else {
            state.colors(p)
        };
        let label = if self.closing {
            "Encerrando · aguarde"
        } else if self.busy {
            "Operação em andamento"
        } else {
            state.label()
        };
        container(
            row![
                text(if state == EvidenceState::Approved && !self.busy {
                    "✓"
                } else {
                    "•"
                })
                .size(14),
                text(label).size(13)
            ]
            .spacing(6),
        )
        .padding([5, 9])
        .style(move |_| design::panel(bg, fg, bg))
        .into()
    }
    fn workspace(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let available = self.project_available();
        let input = text_input("/caminho/do/projeto", &self.path)
            .id("workspace")
            .size(15)
            .padding(10)
            .style(move |_, status| {
                let focused = matches!(status, text_input::Status::Focused { .. });
                text_input::Style {
                    background: p.surface_base.into(),
                    border: iced::Border {
                        color: if focused {
                            p.focus
                        } else {
                            p.border_interactive
                        },
                        width: if focused { 2.0 } else { 1.0 },
                        radius: 4.0.into(),
                    },
                    icon: p.icon_primary,
                    placeholder: p.text_muted,
                    value: p.text_primary,
                    selection: p.surface_selected,
                }
            });
        let input = if available {
            input.on_input(Message::Path).on_submit(Message::Select)
        } else {
            input
        };
        let input = self.tracked_input(input, 2);
        let entry = self.surface == Surface::Start;
        let path_control: Element<'_, Message> = if entry {
            row![
                input,
                self.control(
                    273,
                    "Escolher pasta…",
                    (available && self.picker.is_none()).then_some(Message::ChooseFolder)
                )
            ]
            .spacing(8)
            .align_y(Alignment::Center)
            .into()
        } else {
            input
        };
        let mut form = column![
            text("Caminho de um diretório existente").size(14),path_control,
            row![self.styled_control(3,if entry {"Validar e abrir pasta"} else {"Validar diretório"},available.then_some(Message::Select),if entry && self.selected {ButtonRole::Secondary} else {ButtonRole::Primary}),text(if self.selected{"Diretório validado"}else if self.busy {"Operação em andamento"} else {"Validação necessária"}).size(13).color(p.text_secondary)].spacing(12).align_y(Alignment::Center).wrap(),
            self.paragraph(if entry {"A pasta será validada antes de abrir a tarefa local. Nenhuma tarefa é executada nesta etapa."} else {"A execução cria uma pasta exclusiva de tentativa. Seus arquivos existentes são preservados."})
        ].spacing(12);
        if entry && self.picker.is_some() {
            form = form.push(
                self.paragraph("Seletor de pasta aberto. Cancelar preserva o trabalho atual."),
            );
        }
        if entry && let Some(error) = &self.picker_error {
            form = form.push(self.notice("Não foi possível escolher a pasta", error.clone()));
        }
        if let Some(error) = &self.workspace_error {
            form = form.push(
                container(
                    column![
                        text("Não foi possível abrir a pasta")
                            .font(HEADING_FONT)
                            .size(15),
                        text(error).size(14).wrapping(text::Wrapping::WordOrGlyph),
                        text("Revise o caminho e valide novamente.").size(14)
                    ]
                    .spacing(6),
                )
                .padding(12)
                .width(Length::Fill)
                .style(move |_| design::panel(p.error_bg, p.error_fg, p.border_decorative)),
            );
        }
        self.section(
            if entry {
                "Abrir pasta existente"
            } else {
                "Diretório do projeto"
            },
            if entry {
                "Trabalhe a partir dos arquivos no seu computador"
            } else {
                "Seleção local · nenhum processo é iniciado ao validar"
            },
            form.into(),
        )
    }
    pub(super) fn welcome_control<'a>(
        &self,
        id: usize,
        label: &'a str,
        message: Option<Message>,
        role: ButtonRole,
    ) -> Element<'a, Message> {
        let button = self.styled_control(id, label, message, role);
        let button = if matches!(id, 270 | 273 | 274 | 275 | 276) {
            button.width(Length::Fill)
        } else {
            button
        };
        container(button).id(format!("welcome-control-{id}")).into()
    }
    pub(super) fn welcome_error(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut errors = column![].spacing(10);
        if let Some(error) = &self.workspace_error {
            errors = errors.push(container(column![
                text("Não foi possível abrir o projeto").font(HEADING_FONT).size(15),
                text(error).size(14).wrapping(text::Wrapping::WordOrGlyph),
                text(if self.surface == Surface::NewProject {"Revise o nome e a pasta de destino."} else {"Escolha outra pasta ou revise o caminho. Se for um projeto recente, você também pode removê-lo da lista."}).size(14)
            ].spacing(6)).padding(12).width(Length::Fill).style(move |_| design::panel(p.error_bg, p.error_fg, p.border_decorative)));
        }
        if let Some(error) = &self.picker_error {
            errors = errors.push(self.notice("Seletor de pastas indisponível", error.as_str()));
        }
        errors.into()
    }
    /// S02 in the canvas vocabulary: S01 header and band, then one white
    /// card with the canvas field, destination and action styles.
    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    pub(super) fn new_project_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let available = self.project_available();
        let field_style = |id: usize| {
            let focused = self.focus == Some(id);
            move |_: &iced::Theme, status| {
                let mut style = design::input_style(p, status);
                if !focused {
                    style.border.color = p.input_border;
                    style.border.width = 1.0;
                }
                style.border.radius = 3.0.into();
                style
            }
        };
        let name = text_input("meu-projeto", &self.project_name)
            .id("project-name")
            .size(13)
            .padding([6, 8])
            .style(field_style(290));
        let name = if available {
            name.on_input(Message::ProjectName)
                .on_submit(Message::InputFocused(290))
        } else {
            name
        };
        let parent = text_input("/caminho/da/pasta", &self.project_parent)
            .id("project-parent")
            .size(13)
            .font(crate::design::CODE_FONT)
            .padding([6, 8])
            .style(field_style(291));
        let parent = if available {
            parent
                .on_input(Message::ProjectParent)
                .on_submit(Message::InputFocused(291))
        } else {
            parent
        };
        let label = |value: &'static str| {
            text(value)
                .size(12.5)
                .font(HEADING_FONT)
                .color(p.text_primary)
        };
        let ready = std::path::Path::new(&self.project_parent).is_absolute()
            && !self.project_name.is_empty();
        let destination = std::path::Path::new(&self.project_parent).join(&self.project_name);
        let destination = container(
            column![
                super::kit::caps(p, "Destino completo"),
                if ready {
                    super::kit::mono(destination.display().to_string(), 12.0, p.text_primary)
                        .wrapping(text::Wrapping::WordOrGlyph)
                } else {
                    text("Preencha o nome e o caminho absoluto da pasta de destino.")
                        .size(12.5)
                        .color(p.text_muted)
                }
            ]
            .spacing(4),
        )
        .padding([10, 12])
        .width(Length::Fill)
        .style(move |_| super::kit::boxed(Some(p.header_bg), p.pane_border, 1.0, 6.0));
        let mut card = column![
            column![
                label("Nome do projeto"),
                container(self.tracked_input(name, 290)).id("welcome-control-290"),
            ]
            .spacing(6),
            column![
                label("Criar dentro de · caminho absoluto"),
                row![
                    container(self.tracked_input(parent, 291))
                        .id("welcome-control-291")
                        .width(Length::Fill),
                    container(super::kit::action(
                        p,
                        super::kit::Kind::Secondary,
                        self.focus == Some(292),
                        Some("i-folder-open"),
                        "Escolher…",
                        available.then_some(Message::ChooseFolder),
                        30.0
                    ))
                    .id("welcome-control-292"),
                ]
                .spacing(6)
                .align_y(Alignment::Center),
            ]
            .spacing(6),
            destination,
            text("Criar e abrir cria somente uma pasta vazia no destino acima. Arquivos existentes são preservados; nenhuma tarefa ou comando é iniciado.")
                .size(12.5)
                .color(p.text_secondary),
            self.welcome_error(),
        ]
        .spacing(14);
        if self.busy {
            card = card.push(self.paragraph(
                "Criando e abrindo o projeto… Aguarde o resultado antes de tentar novamente.",
            ));
        }
        if self.picker.is_some() {
            card = card.push(self.paragraph("Selecione a pasta que receberá o novo projeto."));
        }
        card = card.push(
            row![
                container(super::kit::action(
                    p,
                    super::kit::Kind::Primary,
                    self.focus == Some(293),
                    Some("i-plus"),
                    "Criar e abrir",
                    available.then_some(Message::CreateProject),
                    30.0
                ))
                .id("welcome-control-293"),
                container(super::kit::action(
                    p,
                    super::kit::Kind::Secondary,
                    self.focus == Some(294),
                    None,
                    "Cancelar",
                    (!self.busy && !self.closing).then_some(Message::Navigate(Surface::Start)),
                    30.0
                ))
                .id("welcome-control-294"),
            ]
            .spacing(6),
        );
        let band = container(
            row![
                container(super::kit::art("i-t-plus", 36.0))
                    .center_x(52)
                    .center_y(52)
                    .style(move |_| super::kit::boxed(
                        Some(p.shell_deep),
                        p.chrome_border,
                        1.0,
                        12.0
                    )),
                column![
                    text("Novo projeto")
                        .size(22)
                        .font(HEADING_FONT)
                        .color(p.text_shell),
                    text("Crie uma pasta vazia e abra-a no Ox.")
                        .size(13)
                        .color(p.chrome_muted)
                ]
                .spacing(3)
            ]
            .spacing(18)
            .align_y(Alignment::Center),
        )
        .padding(iced::Padding {
            top: 22.0,
            right: 28.0,
            bottom: 20.0,
            left: 28.0,
        })
        .width(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.shell_bg.into()),
            ..Default::default()
        });
        let card = container(column![
            container(
                row![
                    super::kit::icon("i-folder", 15.0, p.text_secondary),
                    text("Pasta do projeto")
                        .size(12)
                        .font(HEADING_FONT)
                        .color(p.text_primary)
                ]
                .spacing(7)
                .align_y(Alignment::Center)
            )
            .padding([0, 10])
            .center_y(30)
            .width(Length::Fill)
            // Rounded like the card's inner edge, so the fill stays inside
            // the border's arc.
            .style(move |_| container::Style {
                background: Some(p.toolbar_bg.into()),
                border: iced::Border {
                    radius: iced::border::Radius {
                        top_left: 5.0,
                        top_right: 5.0,
                        bottom_right: 0.0,
                        bottom_left: 0.0,
                    },
                    ..iced::Border::default()
                },
                ..Default::default()
            }),
            super::kit::line(p.pane_border, false),
            container(card).padding([16, 18])
        ])
        .padding(1)
        .max_width(640)
        .style(move |_| super::kit::boxed(Some(p.surface_base), p.pane_border, 1.0, 6.0));
        // High contrast: a rule separates the band from the page, as in S01.
        let rule = (self.appearance == crate::design::Appearance::HighContrast)
            .then(|| super::kit::line(p.pane_border, false));
        column![
            band,
            column(rule),
            scrollable(
                container(card)
                    .padding(if self.width < 900.0 { 16 } else { 28 })
                    .center_x(Length::Fill)
            )
            .id("main")
            .direction(design::thin_scrollbar())
            .style(design::scrollable_style(p))
            .height(Length::Fill)
            .width(Length::Fill)
        ]
        .height(Length::Fill)
        .width(Length::Fill)
        .into()
    }
    fn task_actions(&self) -> Element<'_, Message> {
        let available = !self.busy && !self.closing;
        let start = available && self.selected;
        let verify = available && self.result;
        self.section("Tarefa local controlada","Escolha um cenário. O término do processo não aprova o resultado.",column![
            row![
                self.styled_control(4,"Executar correto",start.then_some(Message::Start("good")),ButtonRole::Primary),
                self.control(5,"Executar incorreto",start.then_some(Message::Start("bad"))),
                self.control(6,"Provocar falha",start.then_some(Message::Start("failure"))),
                self.control(7,"Exercitar prazo",start.then_some(Message::Start("hang")))
            ].spacing(8).wrap(),
            rule::horizontal(1),
            row![
                self.styled_control(8,"Cancelar operação",self.busy.then_some(Message::Cancel),ButtonRole::Danger),
                self.styled_control(9,"Verificar resultado",verify.then_some(Message::Verify),ButtonRole::Primary),
                self.control(10,"Atualizar inputs",verify.then_some(Message::Refresh))
            ].spacing(8).wrap(),
            self.paragraph("Prazo do subprocesso: 10 segundos. Cancelamento e fechamento aguardam o término observado; não prometem desfazer arquivos.")
        ].spacing(12).into())
    }
    fn evidence(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let raw = column(self.status.lines().map(|line| {
            text(line)
                .size(13)
                .font(CODE_FONT)
                .wrapping(text::Wrapping::WordOrGlyph)
                .width(Length::Fill)
                .into()
        }))
        .spacing(0);
        self.section("Observação e evidências","Diagnóstico original · histórico em memória · atualidade depende de atualização explícita",column![
            self.evidence_badge(),
            self.paragraph("Aprovação técnica vale para o critério e os inputs observados. Aceite humano não é registrado por este fluxo."),
            container(raw).padding(12).width(Length::Fill).style(move |_|design::panel(p.unknown_bg,p.text_primary,p.border_decorative))
        ].spacing(12).into())
    }
    fn document_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let names = ["shell.rs", "workbench.rs", "Cargo.toml"];
        let sources = [
            include_str!("../shell.rs"),
            include_str!("../workbench.rs"),
            include_str!("../../Cargo.toml"),
        ];
        let mut files = column![
            text("ARQUIVOS DE REFERÊNCIA").size(12),
            text("ox-ui / fonte embutida").size(13)
        ]
        .spacing(8);
        let mut tabs = row![].spacing(4);
        for (index, name) in names.iter().enumerate() {
            files = files.push(
                self.styled_control(
                    250 + index,
                    name,
                    Some(Message::DemoDocument(index)),
                    ButtonRole::Navigation(index == self.demo_document),
                )
                .width(Length::Fill),
            );
            // Tabs and tree share selection, but retain distinct focus targets.
            tabs = tabs.push(self.styled_control(
                253 + index,
                name,
                Some(Message::DemoDocument(index)),
                ButtonRole::Navigation(index == self.demo_document),
            ));
        }
        let source = sources[self.demo_document];
        let code = column(source.lines().enumerate().map(|(i, line)| {
            row![
                text(format!("{:>3}", i + 1))
                    .font(CODE_FONT)
                    .size(13)
                    .color(p.text_muted)
                    .width(40),
                text(line)
                    .font(CODE_FONT)
                    .size(15)
                    .wrapping(text::Wrapping::WordOrGlyph)
                    .width(Length::Fill)
            ]
            .spacing(12)
            .into()
        }))
        .spacing(5);
        let editor = container(
            column![
                tabs.wrap(),
                text(format!(
                    "ox-ui / {} · somente leitura",
                    names[self.demo_document]
                ))
                .size(13),
                scrollable(code).height(360)
            ]
            .spacing(10),
        )
        .padding(12)
        .width(Length::Fill)
        .style(move |_| design::panel(p.editor_bg, p.text_primary, p.border_interactive));
        let inspector = self.section("Inspeção", "Origem e limites", column![
            self.paragraph(format!("Arquivo: {}", names[self.demo_document])),
            self.paragraph(format!("{} linhas · UTF-8", source.lines().count())),
            self.paragraph("Origem: fonte do Ox incorporada no build. Não corresponde ao diretório selecionado."),
            self.paragraph("Leitura demonstrativa. Salvar, LSP e alterações concorrentes aguardam serviço de documentos.")
        ].spacing(10).into());
        let work: Element<'_, Message> = if self.width >= 1400.0 && self.surface != Surface::Focus {
            row![
                container(files).width(180),
                editor,
                container(inspector).width(240)
            ]
            .spacing(12)
            .into()
        } else {
            column![files, editor, inspector].spacing(12).into()
        };
        column![self.notice("DEMONSTRAÇÃO · arquivos embutidos", "Selecione um arquivo na árvore ou nas abas. Nenhuma leitura ou escrita no seu projeto é realizada. Problemas, testes e rastro ficam no painel de ferramentas (Ctrl+J)."),work]
            .spacing(self.density.gap())
            .into()
    }
    fn relationship_map(&self) -> Element<'_, Message> {
        let node = |title, caption| self.notice(title, caption);
        let map: Element<'_, Message> = if self.width >= 1200.0 {
            row![
                container(node("ox-app", "Entrada da aplicação")).width(160),
                text("→").size(24),
                container(node("ox-ui", "Apresentação")).width(160),
                text("→").size(24),
                column![
                    node("ox-agent", "Supervisão"),
                    node("ox-verification", "Critérios e snapshots")
                ]
                .spacing(12)
            ]
            .spacing(12)
            .align_y(Alignment::Center)
            .into()
        } else {
            column![
                node("ox-app", "↓ depende de ox-ui"),
                node("ox-ui", "↓ depende de ox-agent e ox-verification"),
                node("ox-agent / ox-verification", "Supervisão / evidência")
            ]
            .spacing(8)
            .into()
        };
        column![map,self.paragraph("Origem: manifests Cargo do Ox. Setas representam dependências declaradas, não chamadas extraídas ou atividade em execução.")].spacing(12).into()
    }
    fn agent_roles(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut rows = column![
            row![
                text("PAPEL").width(Length::Fill),
                text("RESPONSABILIDADE").width(Length::Fill),
                text("INSTÂNCIA").width(Length::Fill)
            ]
            .spacing(12)
        ]
        .spacing(10);
        for (role, purpose) in [
            ("Planejador", "Intenção e etapas"),
            ("Implementador", "Alterações propostas"),
            ("Revisor", "Inspeção independente"),
            ("Verificador", "Critérios e evidências"),
        ] {
            rows = rows.push(rule::horizontal(1)).push(
                row![
                    text(role).size(14).width(Length::Fill),
                    text(purpose).size(14).width(Length::Fill),
                    text("Não integrada")
                        .size(14)
                        .color(p.text_muted)
                        .width(Length::Fill)
                ]
                .spacing(12),
            );
        }
        self.section(
            "Papéis de referência",
            "DEMONSTRAÇÃO · não configura agentes nem inicia instâncias",
            rows.into(),
        )
    }
    fn architecture_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mode = row![
            self.styled_control(
                240,
                "Estrutural",
                Some(Message::GraphMode(false)),
                ButtonRole::Navigation(!self.graph_exploratory)
            ),
            self.styled_control(
                241,
                "Exploratório",
                Some(Message::GraphMode(true)),
                ButtonRole::Navigation(self.graph_exploratory)
            )
        ]
        .spacing(8)
        .wrap();
        let title = if self.graph_exploratory {
            "Modo exploratório · consulta do grafo pendente"
        } else {
            "Modo estrutural · mapa documental da fundação"
        };
        self.section(title,"Relações declaradas no código do Ox; não extraídas do diretório selecionado",column![
            mode,
            self.relationship_map(),
            container(text("Confirmada: linha contínua + origem. Inferida: tracejado + hipótese. Desconhecida: ausência de confirmação.").size(14)).padding(12).style(move |_|design::panel(p.domain_architecture_bg,p.domain_architecture_fg,p.border_decorative)),
            self.unavailable("Consultar grafo do projeto")
        ].spacing(12).into())
    }
    fn observability_view(&self) -> Element<'_, Message> {
        let metric = |label| {
            self.section(
                label,
                "Fonte ainda não integrada",
                column![
                    text("—").font(HEADING_FONT).size(28),
                    self.paragraph("Indisponível · não significa zero")
                ]
                .spacing(6)
                .into(),
            )
        };
        column![
            row![metric("Tokens consumidos"),metric("Cache utilizado")].spacing(12).wrap(),
            row![metric("Custo observado"),metric("Contexto atual")].spacing(12).wrap(),
            self.section("Séries e proveniência","Sem coletor, período ou amostras",self.notice("Sem dados disponíveis","Não há série temporal a desenhar. Quando houver dados, cada série terá unidade, período, escopo e origem; estimativas serão identificadas.")),
            self.unavailable("Inspecionar métricas")
        ].spacing(self.density.gap()).into()
    }
    fn review_view(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        if !self.demo {
            return column![
                self.section("Alterações e verificação","Nenhuma alteração registrada por uma tarefa",self.pane_empty("i-git-commit","Nada para revisar","Revisões aparecem quando uma tarefa registra alterações no projeto; esta versão ainda não produz diffs.")),
                self.evidence()
            ].spacing(self.density.gap()).into();
        }
        column![
            self.section("Alterações e verificação","Demonstração · nenhum arquivo foi alterado por esta tela",column![
                self.notice("DEMONSTRAÇÃO DE DIFF","Dados de demonstração para avaliar legibilidade de adições e remoções; não representam mudanças do seu projeto."),
                container(text("− demonstracao: cor=ambar").font(CODE_FONT).size(15)).padding(10).width(Length::Fill).style(move |_|design::panel(p.diff_remove_bg,p.error_fg,p.error_fg)),
                container(text("+ demonstracao: cor=azul").font(CODE_FONT).size(15)).padding(10).width(Length::Fill).style(move |_|design::panel(p.diff_add_bg,p.success_fg,p.success_fg)),
                self.unavailable("Aceitar alterações")
            ].spacing(12).into()),self.evidence()
        ].spacing(self.density.gap()).into()
    }
    fn capability_view(&self) -> Element<'_, Message> {
        let body:Element<'_,Message>=match self.surface {
            Surface::Agents|Surface::AgentSettings|Surface::Orchestration=>column![
                self.agent_roles(),
                self.section("Definições e instâncias","Papéis não são estados de execução",column![
                    self.notice("Nenhum agente de IA conectado","O runtime local supervisiona processos controlados. Isso não configura um provedor ou uma instância de agente."),
                    self.paragraph("Contrato da instância: definição → tarefa → execução/tentativa → atividade → evidência. Permissões e confirmação pertencem ao domínio."),
                    self.unavailable("Configurar instância")
                ].spacing(12).into()),
                self.section("Plano e dependências","Composição da futura supervisão",self.notice("Sem plano de orquestração","Etapas terão identidade e dependências. Etapas concluídas não serão convertidas em porcentagem de tempo restante."))
            ].spacing(12).into(),
            Surface::Context=>self.section("Fontes e validade","Contratos previstos para contexto incremental",column![
                self.notice("Índice indisponível","Nenhum arquivo do diretório foi indexado. Resultados futuros precisam de snapshot, origem, método e validade."),
                self.paragraph("Extração sintática, resolução semântica e inferência serão identificadas separadamente. Similaridade não comprova uma chamada entre símbolos."),
                self.unavailable("Consultar contexto")
            ].spacing(12).into()),
            Surface::Providers=>self.section("Provedores e modelos","Conexão exige escopo de transmissão e autorização",column![
                self.notice("Nenhum provedor integrado","Não há envio de código, credenciais ou solicitações a modelos nesta interface."),
                self.paragraph("A configuração futura mostrará disponibilidade, capacidades e dados potencialmente transmitidos. Preço e limites só serão exibidos com fonte e período."),
                self.unavailable("Conectar provedor")
            ].spacing(12).into()),
            Surface::Tools=>self.section("Plugin Host e ferramentas","Fundação disponível como API independente",column![
                self.notice("Host ainda não conectado ao desktop","O contrato local de plugins possui negociação e ciclo de vida. Um manifesto não comprova isolamento do sistema operacional."),
                self.paragraph("LSP e serviços avançados serão opcionais via plugins. Navegar nesta tela não inicia processos."),
                self.unavailable("Gerenciar plugins")
            ].spacing(12).into()),
            Surface::Decisions=>self.section("Caixa de decisões","Solicitação → consequência → resposta → confirmação",column![
                self.notice("Nenhuma caixa de decisões integrada","A tela não deduz permissões a partir de arquivos, planos, skills ou silêncio do usuário."),
                self.paragraph("Cada decisão futura terá escopo, identidade, validade e consequência. Solicitar, responder e aplicar são etapas distintas."),
                self.unavailable("Responder decisão")
            ].spacing(12).into()),
            Surface::Sdd=>self.section("Artefatos portáveis","Arquivos são a autoridade; não há parser integrado ao desktop",column![
                self.notice("spec.md","Requisitos, atores, invariantes e critérios de aceitação."),
                self.notice("plan.md / tasks.md","Decisões e riscos, métodos consultados, dependências e trabalho verificável."),
                self.notice("traceability.json / evidence.json","Vínculo entre critério, implementação, oráculo e observação; hashes não substituem avaliação semântica."),
                self.unavailable("Abrir SDD do projeto")
            ].spacing(12).into()),
            Surface::Skills=>self.section("Descoberta e uso de competências","Biblioteca do repositório e skills do projeto do usuário são contextos distintos",column![
                self.notice("Disponível → indicada → selecionada → consultada → usada","Nenhuma dessas etapas concede autorização de execução ou prova aceitação do produto."),
                self.paragraph("A biblioteca do Ox orienta este desenvolvimento. O carregamento e o registro de skills de projetos do usuário ainda não estão integrados ao aplicativo."),
                self.unavailable("Carregar skills do projeto")
            ].spacing(12).into()),
            _=>self.unavailable("Operação não integrada"),
        };
        body
    }
    /// Content of a tool window, hosted by the bottom dock.
    /// Content of a docked tool window, in the canvas pane language: a
    /// compact caption for the local evidence, or an empty state with a line
    /// glyph and its reason when the integration does not exist.
    pub(super) fn tool_content(&self, surface: Surface) -> Element<'_, Message> {
        let p = self.appearance.palette();
        match surface {
            Surface::Tests | Surface::Trace => column![
                row![
                    text(if surface == Surface::Tests {"Oráculo local"} else {"Tentativa e observações"}).size(12.5).font(HEADING_FONT).color(p.text_primary),
                    text("Informação do Controller atual; não é streaming de logs").size(12).color(p.text_muted)
                ].spacing(10).align_y(Alignment::Center).wrap(),
                self.evidence()
            ].spacing(10).into(),
            Surface::Problems if self.demo => self.pane_empty("i-warn","Sem diagnósticos na demonstração","A demonstração não lê diagnósticos do projeto."),
            Surface::Problems => self.pane_empty("i-warn","Sem provedor de diagnósticos","Não há análise LSP conectada. Ausência de dados não significa ausência de problemas no projeto."),
            _ => self.pane_empty("i-terminal","Terminal não integrado","Esta versão não captura stdout/stderr nem abre um shell; nenhuma saída é simulada."),
        }
    }
    fn group_label(surface: Surface) -> &'static str {
        match surface.group() {
            "PROJETO" => "Projeto",
            "TRABALHO" => "Trabalho",
            "CAPACIDADES" => "Capacidades",
            "PREFERÊNCIAS" => "Preferências",
            _ => "Bancada",
        }
    }
    /// Evidence state belongs to the local task; other destinations omit it.
    pub(super) const fn shows_task_evidence(surface: Surface) -> bool {
        matches!(
            surface,
            Surface::Project | Surface::Tasks | Surface::Activity | Surface::Recovery
        )
    }
    fn content(&self) -> Element<'_, Message> {
        if self.surface == Surface::Start {
            return self.start_view();
        }
        if self.surface == Surface::Tools {
            return self.tools_view();
        }
        if self.surface == Surface::NewProject {
            return self.new_project_view();
        }
        if matches!(self.surface, Surface::Editor | Surface::Focus) {
            return column![
                text(self.surface.title()).font(HEADING_FONT).size(20),
                self.document_view()
            ]
            .spacing(self.density.gap())
            .into();
        }
        let p = self.appearance.palette();
        let mut trail = row![
            text(format!(
                "{} › {}",
                Self::group_label(self.surface),
                self.surface.title()
            ))
            .size(12)
            .color(p.text_muted),
            space::horizontal(),
        ]
        .spacing(12)
        .align_y(Alignment::Center);
        if Self::shows_task_evidence(self.surface) {
            trail = trail.push(self.evidence_badge());
        }
        let mut body = column![
            trail.wrap(),
            text(self.surface.title()).font(HEADING_FONT).size(24),
            self.paragraph(self.surface.summary()),
            self.info_bar(self.surface.backend(), self.surface.dependency())
        ]
        .spacing(self.density.gap());
        if let Some(error) = &self.history_error {
            body = body.push(self.notice("Histórico de projetos", error.as_str()));
        }
        let contents:Element<'_,Message>=match self.surface {
            Surface::Project=>column![self.workspace(),self.section("Capacidades do projeto","Disponibilidade real, sem inferir indexação ou agentes",self.notice("Fundação local","Tarefa controlada, supervisão e verificação independente. Editor, agentes de IA, contexto, grafos e persistência têm integração própria pendente."))].spacing(12).into(),
            Surface::Tasks=>column![self.workspace(),self.task_actions(),self.evidence()].spacing(self.density.gap()).into(),
            Surface::NewTask=>container(self.section("Intenção da tarefa","Rascunho de apresentação · preservado apenas nesta sessão",column![
                text("Objetivo e restrições").size(14),self.tracked_input(text_input("Descreva o resultado esperado",&self.draft).id("task-draft").size(15).padding(10).on_input(Message::Draft).on_submit(Message::InputFocused(230)),230),
                self.notice("Contexto e plano","O planejador futuro deverá explicitar fontes, critérios e consequências antes da execução."),
                self.unavailable("Planejar tarefa")
            ].spacing(12).into())).max_width(880).into(),
            Surface::Activity=>column![
                self.section("Tentativa e observações","Informação do Controller atual; não é streaming de logs",self.notice("Verificação independente","O produtor grava o candidato e o oráculo compara identidade e conteúdo. Atualizar inputs reavalia a atualidade sem executar o oráculo.")),self.evidence()
            ].spacing(12).into(),
            Surface::Problems|Surface::Tests|Surface::Trace|Surface::Terminal=>self.tool_content(self.surface),
            Surface::Architecture=>self.architecture_view(),
            Surface::Observability=>self.observability_view(),
            Surface::Review=>self.review_view(),
            Surface::Recovery=>column![self.section("Efeitos e recuperação","Cancelamento não significa reversão",self.notice("Preservação primeiro","Os arquivos exclusivos de tentativa permanecem no diretório. Sem serviço de recuperação, esta tela não oferece rollback nem garante desfazer efeitos.")),self.evidence()].spacing(12).into(),
            _=>self.capability_view(),
        };
        if self.details {
            body=body.push(self.notice("Limites desta execução","Processos locais controlados, sem sandbox, agentes remotos ou histórico persistente de tarefas. A interface representa capacidades previstas separadamente das integrações reais."));
        }
        body.push(contents).into()
    }
    #[expect(
        clippy::too_many_lines,
        reason = "declarative layout of one canvas artboard region"
    )]
    fn navigation(&self) -> Element<'_, Message> {
        const HEADING_HEIGHT: u32 = 36;
        const ITEM_HEIGHT: u32 = 32;

        let p = self.appearance.palette();
        let fade = self.sidebar_openness().mul_add(2.0, -1.0).clamp(0.0, 1.0);
        let labels_alpha = fade * fade * 2.0f32.mul_add(-fade, 3.0);
        let in_motion = self.navigation_transition.is_some();
        let rail_idle = !self.navigation_open && !in_motion;
        let wrapping = if in_motion {
            text::Wrapping::None
        } else {
            text::Wrapping::WordOrGlyph
        };
        let mut items = column![].spacing(3);
        let mut group = "";
        for surface in Self::navigation_order() {
            if surface.group() != group {
                group = surface.group();
                let heading: Element<'_, Message> = if labels_alpha > 0.0 {
                    container(
                        text(Self::group_label(surface))
                            .size(12)
                            .color(p.text_muted.scale_alpha(labels_alpha)),
                    )
                    .padding([0, 8])
                    .into()
                } else if group == "PROJETO" {
                    space::horizontal().into()
                } else {
                    rule::horizontal(1).into()
                };
                items = items.push(
                    container(heading)
                        .center_y(HEADING_HEIGHT)
                        .width(Length::Fill),
                );
            }
            let selected = self.surface == surface;
            let focused = self.focus == Some(surface.id());
            let marker = container(space::horizontal())
                .width(3)
                .height(18)
                .style(move |_| container::Style {
                    background: selected.then_some(p.selection_indicator.into()),
                    ..Default::default()
                });
            let mut content = row![
                marker,
                super::icons::icon(super::icons::Kind::Destination(surface))
            ]
            .spacing(8)
            .align_y(Alignment::Center);
            if labels_alpha > 0.0 {
                let color = if selected {
                    p.text_primary
                } else {
                    p.text_secondary
                };
                content = content.push(
                    text(surface.title())
                        .size(14)
                        .color(color.scale_alpha(labels_alpha))
                        .line_height(text::LineHeight::Absolute(iced::Pixels(16.0)))
                        .wrapping(wrapping),
                );
            }
            let button = iced::widget::button(container(content).center_y(ITEM_HEIGHT))
                .padding([0, 5])
                .width(Length::Fill)
                .on_press(Message::Navigate(surface))
                .style(move |_, status| {
                    design::button_style(p, ButtonRole::Navigation(selected), focused, status)
                });
            let control: Element<'_, Message> = if rail_idle {
                super::hint::show(
                    button,
                    surface.title(),
                    p,
                    super::hint::Position::Right,
                    super::hint::Activation::HoverOrFocus(focused),
                )
            } else {
                button.into()
            };
            items = items.push(container(control).id(iced::widget::Id::from(format!(
                "navigation-control-{}",
                surface.id()
            ))));
        }
        let title: Element<'_, Message> = if labels_alpha > 0.0 {
            text("EXPLORADOR")
                .font(HEADING_FONT)
                .size(12)
                .color(p.text_secondary.scale_alpha(labels_alpha))
                .into()
        } else {
            space::horizontal().into()
        };
        let panel = column![
            container(title).padding([0, 12]).center_y(HEADING_HEIGHT),
            rule::horizontal(1),
            scrollable(items.padding([8, 4]))
                .id("navigation")
                .direction(design::thin_scrollbar())
                .style(design::scrollable_style(p))
                .height(Length::Fill),
        ];
        container(panel)
            .width(self.sidebar_width())
            .height(Length::Fill)
            .clip(true)
            .style(move |_| container::Style {
                background: Some(p.explorer_bg.into()),
                text_color: Some(p.text_primary),
                ..Default::default()
            })
            .into()
    }
    fn command_palette(&self) -> Element<'_, Message> {
        let p = self.appearance.palette();
        let mut results = column![].spacing(4);
        for (i, surface) in self.command_matches().into_iter().enumerate() {
            results = results.push(
                self.styled_control(
                    surface.id(),
                    surface.title(),
                    Some(Message::Navigate(surface)),
                    ButtonRole::Navigation(self.command_selection == i),
                )
                .width(Length::Fill),
            );
        }
        if self.command_matches().is_empty() {
            results = results.push(
                self.paragraph("Nenhuma tela encontrada. Tente um nome ou código, como S04."),
            );
        }
        container(
            column![
                row![
                    text("Ir para uma tela").size(22).font(HEADING_FONT),
                    space::horizontal(),
                    self.control(301, "Fechar · Esc", Some(Message::Escape))
                ]
                .spacing(12)
                .wrap(),
                self.paragraph("Busque pelo nome ou código. Enter abre o resultado selecionado."),
                self.tracked_input(
                    text_input("Tarefas, arquitetura, S04…", &self.command)
                        .id("command")
                        .size(16)
                        .padding(12)
                        .on_input(Message::CommandInput)
                        .on_submit(Message::CommandGo),
                    300
                ),
                scrollable(results).height(Length::Fill)
            ]
            .spacing(16),
        )
        .padding(24)
        .max_width(760)
        .height(Length::Fill)
        .style(move |_| design::panel(p.surface_base, p.text_primary, p.border_decorative))
        .into()
    }
    /// Reading width for the primary canvas: artifact views use the full
    /// width; pages keep a controlled line length.
    pub(super) const fn reading_width(surface: Surface) -> f32 {
        match surface {
            Surface::Editor | Surface::Focus | Surface::Architecture | Surface::Tools => {
                f32::INFINITY
            }
            _ => 1200.0,
        }
    }
    fn document_area(&self) -> Element<'_, Message> {
        if !self.dock_visible() {
            return column![self.document_heading(), self.main_panel(None)]
                .width(Length::Fill)
                .height(Length::Fill)
                .into();
        }
        // The tool dock takes 30% of the work area, on whole units so the
        // rules between document and dock stay sharp.
        column![
            self.document_heading(),
            iced::widget::responsive(move |size| {
                let dock = (size.height * 0.3).round();
                column![
                    self.main_panel(Some((size.height - dock).floor())),
                    self.dock_panel(dock)
                ]
                .into()
            })
        ]
        .width(Length::Fill)
        .height(Length::Fill)
        .into()
    }

    fn main_panel(&self, height: Option<f32>) -> Element<'_, Message> {
        let p = self.appearance.palette();
        // Docked canvas layouts (S12) own their panes and scrolling: they sit
        // on the canvas background with the canvas 6-unit gutter.
        let docked = self.surface == Surface::Tools;
        let main_panel: Element<'_, Message> = if docked {
            container(
                container(self.content())
                    .id("document-content")
                    .width(Length::Fill)
                    .height(Length::Fill),
            )
            .id("document-canvas")
            .width(Length::Fill)
            .height(Length::Fill)
            .into()
        } else {
            scrollable(
                container(
                    container(self.content())
                        .id("document-content")
                        .width(Length::Fill)
                        .max_width(Self::reading_width(self.surface)),
                )
                .id("document-canvas")
                .width(Length::Fill)
                .padding(self.density.inset()),
            )
            .id("main")
            .direction(design::thin_scrollbar())
            .style(design::scrollable_style(p))
            .width(Length::Fill)
            .height(Length::Fill)
            .into()
        };
        container(main_panel)
            .width(Length::Fill)
            .height(height.map_or(Length::Fill, Length::Fixed))
            .style(move |_| container::Style {
                background: Some(if docked { p.canvas_bg } else { p.surface_base }.into()),
                ..Default::default()
            })
            .into()
    }
    /// The palette is modal like a menu: a click on the chrome around it
    /// closes the palette instead of reaching controls outside its Tab order.
    fn modal<'a>(&self, layer: Element<'a, Message>) -> Element<'a, Message> {
        if !self.command_open {
            return layer;
        }
        stack![
            layer,
            mouse_area(
                container(space::horizontal())
                    .width(Length::Fill)
                    .height(Length::Fill)
            )
            .on_press(Message::Escape)
            .interaction(iced::mouse::Interaction::Idle)
        ]
        .into()
    }
    pub(super) fn view(&self) -> Element<'_, Message> {
        if matches!(self.surface, Surface::Settings | Surface::Appearance) && !self.command_open {
            return self.settings_view();
        }
        if self.entry() && !self.command_open {
            return self.entry_view();
        }
        let p = self.appearance.palette();
        let center: Element<'_, Message> = if self.command_open {
            container(self.command_palette())
                .padding(self.density.inset())
                .center_x(Length::Fill)
                .height(Length::Fill)
                .into()
        } else {
            let mut body = row![self.rail()].height(Length::Fill);
            if self.sidebar_width() > 0.5 {
                let divider = super::splitter::divider(
                    p.pane_border,
                    p.selection_indicator,
                    self.sidebar_openness(),
                    self.navigation_open && self.navigation_transition.is_none(),
                    self.navigation_drag,
                );
                body = body.push(self.navigation()).push(divider);
            }
            body.push(self.document_area()).into()
        };
        let mut header = column![self.chrome_bar(), self.toolbar()];
        if self.busy {
            header = header.push(
                container(self.styled_control(
                    214,
                    "Cancelar operação",
                    Some(Message::Cancel),
                    ButtonRole::Danger,
                ))
                .padding([6, 12]),
            );
        }
        let base = container(
            column![
                self.modal(header.into()),
                center,
                self.modal(self.status_bar())
            ]
            .height(Length::Fill),
        )
        .height(Length::Fill)
        .width(Length::Fill)
        .style(move |_| container::Style {
            background: Some(p.workbench_bg.into()),
            text_color: Some(p.text_primary),
            ..Default::default()
        });
        match self.menu {
            Some(menu) => stack![base, self.menu_overlay(menu)]
                .width(Length::Fill)
                .height(Length::Fill)
                .into(),
            None => base.into(),
        }
    }
}
